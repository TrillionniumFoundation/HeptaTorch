# Complete native927 all31 execution archive

This directory preserves the complete evidence of the original 927-function,
31-suite CPU integration run. The recorded result is `SCOPED_PASS` on one
source and native image across all 31 declared finite matrices. The package
contains the original execution data and an independently repeatable archive
readback. It does not report a new numerical execution, canonical credit, or
completion of the full PyTorch rewrite.

## Exact archive identity

| Field | Value |
| --- | --- |
| Compressed bytes | 53,908,564 |
| SHA-256 | `96f70fe1b47e5e1eb6908691078e2dbe0a4e14b0892b8d3a42f4f56b118b86a9` |
| Compression | One complete XZ stream containing one complete TAR |
| Git binary parts | 9, numbered 000 through 008 |
| Raw execution files | 20,030, totaling 881,068,596 bytes |
| Captured execution inputs | 320 intact snapshots |
| Verified TAR members | 20,372 including the complete MANIFEST.json |
| Verified payload bytes | 905,321,686 |
| Decompressed bytes through XZ EOF | 930,877,440 |
| Source SHA-256 | `e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b` |
| Native image SHA-256 | `7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d` |

`archive.json` gives the complete ordered part inventory, byte offsets, raw
SHA-256 values, Git blob identities, and evidence identities. Each part is a
raw segment of the compressed archive. No part is individually compressed or
base64 encoded. Concatenation restores the original archive byte for byte.
The archive includes the complete 4,819,374-byte MANIFEST.json, all original
raw files, the full WATCH_INPUTS.json, all input snapshots, and provenance.
No summary replaces those contents.

## Reconstruct and verify

From this directory, with Python 3 and its standard-library XZ support:

```sh
cat native927-complete.tar.xz.part-00[0-8] > native927-complete.tar.xz
python3 -I -S -B verify_archive.py native927-complete.tar.xz \
  --expected-sha256 96f70fe1b47e5e1eb6908691078e2dbe0a4e14b0892b8d3a42f4f56b118b86a9
```

The 10,695-byte `verify_archive.py` is preserved exactly from the existing
portable reader, SHA-256
`44c6791d877753430be46cf6a8bf2100eba7114b6746099ef5a098e4c6fee9ca`.
It checks every declared member, path, size, mode and SHA-256, complete
inventory coverage, input snapshot hashes, the successful original terminal
receipt, all 31 exact passing suites on the same image, both cold-build source
and ELF files, and all 17 compiled object identities for each build. It also
requires a single XZ stream, XZ EOF with no unused or trailing compressed
bytes, and a complete zero-only TAR footer. It reads data without extracting
archive files or executing native code.

`archive-readback.json` records a fresh complete read of the original archive
with this exact reader. Its bytes equal
`provenance/portable-original-verification.json`, the earlier report found
beside that reader. Both report `PASS`, 20,030 raw files and 320 intact input
snapshots. The accompanying process and terminal receipts identify the fresh
readback and its successful completion. `native_execution_performed` is
`false`: this operation verifies the stored execution evidence.

## Complete supporting records

`original-run.json`, `first-build.json`, `second-build.json`,
`BINDINGS.json` and `original-terminal-status.json` are complete unchanged
copies of the original records. The original run has 927 functions and all
31 declared suites. Its two cold builds contain the same 17 object units.
The original 9,433-byte archive reader is retained at
`provenance/verify_archive.original.py` and also remains inside the archive.

`original-archive-receipt.json` and
`original-offline-verification.json` retain the original creation and
verification records. Their historical values, including
`uploaded_to_github: false` at archive creation, are not rewritten.
`upload-receipts/` contains the actual immutable Git blob receipts for all
nine binary parts. The final part was transferred after parts 000 through
007; those earlier parts were reused without retransmission.

`publication-index.json` records the full origin, size, SHA-256, target
mode, and Git blob SHA-1 of every other file in this directory. Existing
binary blob identities and the already published full original-run blob
are reused. A Git commit or branch update is a separate publication step.

The numerical scope remains the original native927 all31 result. The
separate 933-function full32 and full35 work is outside this archive.
