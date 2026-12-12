# columnar-compression

Four column encodings implemented from scratch with byte counts you can check: dictionary for
repeated strings, run-length for long runs, delta for sorted integers, and unsigned LEB128 varints
for small integers. The demo shows where each one wins and where it loses.

## Layout

```
columnar/codecs.py    dict_encode/decode, rle_encode/decode, delta_encode/decode, varint_encode/decode
tests/test_codecs.py  8 tests covering round trips, sizes and rejection cases
demo.py              the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
column                rows  raw bytes   encoded   ratio  round trip
status (dict)        50000     337068    100027    3.37        True
flags (rle)         100066     800528     20360   39.32        True
ts (delta+varint)    50000     400000     50004    8.00        True
counts (varint)      50000     400000     50000    8.00        True

where an encoding hurts: high-cardinality strings and random large integers
  50000 unique ids: raw 727 KiB, dictionary 922 KiB (ratio 0.79, dictionary of 50000 entries)
  50000 random 62-bit ints: raw 391 KiB, varint 439 KiB
```

`python -m pytest -q`:

```
8 passed in 0.01s
```

## What the numbers say

- Dictionary encoding turns 50,000 status strings into 100 KB from 337 KB, a 3.37x saving, because
  the column has four distinct values.
- Run-length encoding wins biggest on run-heavy flags: 800 KB down to 20 KB, 39x, because the column
  has long runs.
- Sorted timestamps with delta plus varint reach 8x (400 KB to 50 KB), and small counts with varint
  alone also reach 8x, since both replace 8-byte integers with one or two bytes.
- The encodings lose where the data has no structure: 50,000 unique ids cost 727 KB raw and 922 KB
  dictionary-encoded (ratio 0.79, because the dictionary itself is the data), and 50,000 random
  62-bit integers cost 391 KB raw against 439 KB as varints.

## Limits

- In-memory Python structures, not a file format: the encoded sizes count the bytes a real file
  would need, but nothing here writes a file or reads one back.
- No compression on top of the encodings, no null handling, no block statistics, no adaptive
  per-block codec choice, which is what real columnar formats do.
- Varint only handles non-negative integers; signed values need a zigzag transform that is not
  included.
- The demo's columns are synthetic and shaped to suit the codecs on purpose, which is the point, but
  it is not a benchmark of real warehouse data.
