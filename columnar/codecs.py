"""Four column encodings you can measure: dictionary, run-length, delta and varint.

Each returns a compact Python structure (not a file format), so the demo can count the
bytes honestly and the tests can round-trip every case.
"""
from __future__ import annotations


# ---------- dictionary ----------
def dict_encode(values):
    """Replace repeated strings with small integer codes."""
    values = list(values)
    if not all(isinstance(v, str) for v in values):
        raise TypeError("dictionary encoding expects strings")
    dictionary: list[str] = []
    index: dict[str, int] = {}
    codes: list[int] = []
    for value in values:
        code = index.get(value)
        if code is None:
            code = len(dictionary)
            index[value] = code
            dictionary.append(value)
        codes.append(code)
    return codes, dictionary


def dict_decode(codes, dictionary):
    codes = list(codes)
    if codes and (min(codes) < 0 or max(codes) >= len(dictionary)):
        raise ValueError("code outside the dictionary")
    return [dictionary[code] for code in codes]


# ---------- run-length ----------
def rle_encode(values):
    """Collapse consecutive equal values into (value, run length) pairs."""
    values = list(values)
    runs = []
    for value in values:
        if runs and runs[-1][0] == value:
            runs[-1][1] += 1
        else:
            runs.append([value, 1])
    return [(value, count) for value, count in runs]


def rle_decode(runs):
    out = []
    for value, count in runs:
        if count < 1:
            raise ValueError("run lengths must be positive")
        out.extend([value] * count)
    return out


# ---------- delta ----------
def delta_encode(values):
    """Store the first value and then the differences."""
    values = list(values)
    if not all(isinstance(v, int) for v in values):
        raise TypeError("delta encoding expects integers")
    if not values:
        return []
    return [values[0]] + [values[i] - values[i - 1] for i in range(1, len(values))]


def delta_decode(deltas):
    out = []
    running = 0
    for i, delta in enumerate(deltas):
        running = delta if i == 0 else running + delta
        out.append(running)
    return out


# ---------- varint ----------
def varint_encode(values) -> bytes:
    """Unsigned LEB128: seven bits per byte, high bit set while more bytes follow."""
    out = bytearray()
    for value in values:
        if not isinstance(value, int):
            raise TypeError("varint encoding expects integers")
        if value < 0:
            raise ValueError("varint encoding expects non-negative integers")
        while True:
            byte = value & 0x7F
            value >>= 7
            if value:
                out.append(byte | 0x80)
            else:
                out.append(byte)
                break
    return bytes(out)


def varint_decode(data: bytes):
    out = []
    value = 0
    shift = 0
    for byte in data:
        value |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            if shift > 63:
                raise ValueError("varint too long")
        else:
            out.append(value)
            value = 0
            shift = 0
    if shift:
        raise ValueError("truncated varint")
    return out
