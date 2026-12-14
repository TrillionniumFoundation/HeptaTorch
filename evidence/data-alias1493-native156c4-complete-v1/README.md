# Complete fixed-three native evidence

The original native job `1a271e36f86-10ced-156c4` completed successfully against source `0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9` and its own ELF `382996fa18e77ab93ba939e2271102402f12ff13e4425575783ea8b5ec272662`.

The bounded suite covers ordinary non-AD data aliases for Half, BFloat16 and Float64, each with shape `[2]`: six aliases, twelve fills and nine releases across three child processes. Root verification binds all 240 raw request/response frames, 1110 exact checks and all 48 original reference snapshots with 14 fields each. Each alias shares Storage while retaining its independent Version identity.

All 69 original evidence files (6,847,666 bytes) were recovered from the 88 original transport parts. All 33 gzip Owner objects were fully decompressed with CRC/EOF checks, covering 20,970,720 expanded bytes and 642 recorded Owner observations. The 120 read-only query/read frames preserve the entire Owner byte image. All 12,860 original SOURCE input rows, including their exact integer metadata, are identical in the 12,868-row native input ledger; the eight additional inputs are explicitly bound.

The read-only transport has six previously recorded physical versions. The remaining 63 identities were captured against each complete original manifest row. Their timestamps and inodes are preserved without claiming they were recorded before the native run. Original read errors and the root verifier's corrected JSON role-order assumption are retained.

## Recheck the existing records

In a fresh copy of this directory, run `python3 root_receiver.py`, then `python3 root_raw_native_v2.py`. The first restores the original files into an absent `restored` directory; the second checks the existing binary frames, raw Owner objects, input ledgers and frozen reference values. Both scripts create new local reports and require absent output destinations. The already verified reports are under `review/`.

These scripts execute no HIA, native tensor program, compiler, or Torch reference. This finite result does not qualify the separate 1524 or1542 candidates, complete upstream operators or derivatives, or all system requirements. Default activation is unchanged. The original observer's full-transition predicates are not newly recomputed by the byte-integrity checker.
