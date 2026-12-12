# F32 binary1525: complete independent comparison

Fresh local native execution and a fresh pinned Torch process both completed
the unchanged **496 recipes / 1,488 add, sub and mul calls**. The independent
integer IEEE reader checked **8,742 output words**. The native/Torch comparison
matched all eleven output snapshot fields, including shape, strides, complete
physical bytes, signed zero, Version and ownership/lifetime observations.

The unchanged physical replay consumed **3,503 frames / 3,472 complete Owner
observations**, representing 2,427,011,328 original Owner bytes. It verified input
immutability, independent outputs, survival after input release and complete
reclamation. The original Torch producer checks input invariance after each
operation but retains only its initial input snapshots; the reader records that
boundary explicitly.

## Complete published bytes

`native-cold.tar.xz.part000` through `part005` contain every file from the actual
cold build and the fresh native execution: **11,336 files / 63,529,762 raw bytes**.
The complete 11,262,544-byte archive has SHA-256
`c34d6814add03d2c8e3f03750264fc4bdd2e4b1b36085d8cf322ff95e10718d3`.
`archive.json` lists every part and every member with exact lengths, hashes and
modes. `reference/` contains all seven original Torch reference files, including
the full compressed observations, maps, process records and both streams.

The official 209,530,490-byte Torch wheel is an external fixed input with SHA
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
It is not duplicated in Git. The wheel and three loaded core members are checked
by the reader. Full environment provenance was checked separately; this finite
reader does not independently certify every installed dependency.

The archive was restored into a fresh directory and every member was physically
read back. The complete comparison was then repeated against those restored
bytes and the published reference. See `restoration.json` and
`restored-comparison.json`. The restorer's first two attempts rejected the
original immutable executable mode `0500`; the final restorer preserves that
original mode. No numerical predicate, source, archive member or input changed.

## Reproduce from this commit

```sh
python3 -I -S -B tools/restore_retained_records.py \
  --manifest evidence/rankn-f32-binary1525-independent-20261212/archive.json \
  --output /new/f32-records
python3 -I -S -B tests/rankn_f32_binary/compare_reference.py \
  --execution /new/f32-records/native \
  --build-report /new/f32-records/cold/native/build.json \
  --reference evidence/rankn-f32-binary1525-independent-20261212/reference \
  --wheel /absolute/pinned-torch-wheel.whl --output /new/comparison.json
```

The twelve focused reader test groups cover integer rounding boundaries,
signed zero, source-byte execution despite stale bytecode caches, reference
record/process/map/EOF corruption, and all eleven snapshot-field mutations.
Their original output is retained in `f32-reader-controls-final.stderr`.

The native source and ELF remain `d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593`
and `eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d`.
This closes the missing independent comparison for this finite CPU F32 matrix.
It does not qualify original35, all exceptional IEEE values, arbitrary alpha,
mixed dtype promotion, AD, other backends or a complete upstream contract.
Full closure remains **0/2,590 native, 0/688 derivative, 0/17 system contracts**.
