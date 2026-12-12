"""How much each column encoding saves on data shaped to suit it."""
import numpy as np

from columnar import (delta_decode, delta_encode, dict_decode, dict_encode,
                      rle_decode, rle_encode, varint_decode, varint_encode)

rng = np.random.default_rng(0)
n = 50000

status = [["pending", "paid", "shipped", "cancelled"][int(i)] for i in rng.integers(0, 4, size=n)]
flags = []
for i in range(n // 10):
    flags.extend([int(rng.integers(0, 2))] * int(rng.integers(1, 40)))
timestamps = sorted(int(t) for t in rng.integers(1_700_000_000, 1_700_100_000, size=n))
counts = rng.integers(0, 40, size=n).tolist()

rows = []
raw = sum(len(s.encode()) for s in status)
codes, dictionary = dict_encode(status)
rows.append(("status (dict)", n, raw, len(codes) * 2 + sum(len(s.encode()) for s in dictionary),
             dict_decode(codes, dictionary) == status))
raw = len(flags) * 8
runs = rle_encode(flags)
rows.append(("flags (rle)", len(flags), raw, len(runs) * 8, rle_decode(runs) == flags))
deltas = delta_encode(timestamps)
raw = len(timestamps) * 8
rows.append(("ts (delta+varint)", n, raw, len(varint_encode(deltas)),
             delta_decode(varint_decode(varint_encode(deltas))) == timestamps))
raw = len(counts) * 8
rows.append(("counts (varint)", n, raw, len(varint_encode(counts)),
             varint_decode(varint_encode(counts)) == counts))

print(f"{'column':<18} {'rows':>7} {'raw bytes':>10} {'encoded':>9} {'ratio':>7} {'round trip':>11}")
for label, count, raw, encoded, ok in rows:
    print(f"{label:<18} {count:>7} {raw:>10} {encoded:>9} {raw / encoded:>7.2f} {str(ok):>11}")

print()
print("where an encoding hurts: high-cardinality strings and random large integers")
random_strings = [f"id-{rng.integers(0, 10**12)}" for _ in range(n)]
raw = sum(len(s.encode()) for s in random_strings)
codes, dictionary = dict_encode(random_strings)
encoded = len(codes) * 4 + sum(len(s.encode()) for s in dictionary)
print(f"  {n} unique ids: raw {raw / 1024:.0f} KiB, dictionary {encoded / 1024:.0f} KiB "
      f"(ratio {raw / encoded:.2f}, dictionary of {len(dictionary)} entries)")
random_ints = rng.integers(0, 2 ** 62, size=n).tolist()
print(f"  {n} random 62-bit ints: raw {n * 8 / 1024:.0f} KiB, varint "
      f"{len(varint_encode(random_ints)) / 1024:.0f} KiB")
