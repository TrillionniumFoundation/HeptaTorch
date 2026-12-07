# Preserved failed shared-image attempt

This is the complete earlier `run-native898-27-v2` attempt. Its execution status
remains **FAIL**. Fifteen of the original nineteen observers completed; the
Half square, reciprocal, sqrt and empty-F32-view observers failed when the
shared observer filesystem ran out of space. The eight additional observers
did not run. The original stderr streams contain `OSError: [Errno 28] No space
left on device`; the four observer `failure.json` files are zero bytes because
those error writers also ran out of space. Those zero-length files are retained
as observed, together with the outer durable failure receipt.

The archive includes both candidate cold builds, actual predecessor builds,
complete original observer streams, receipts, source snapshots and fixed tool
inputs. No completed result was inferred for the interrupted observers.

| Identity | Value |
| --- | --- |
| Original run receipt SHA-256 | `5b01076483bc8974bcae1342226169c364e205193b67ed6482a2f6471a4ba47f` |
| Retained regular files | 2,422 |
| Complete member bytes | 401,644,641 |
| XZ bytes in four parts | 31,550,808 |
| Archive SHA-256 | `d8ac952ca9144a2c6371ee7c00e646a4018f8fe2600953a07a62489daef06aaa` |

The same tar member stream was losslessly recompressed with a 64 MiB LZMA2
dictionary. The manifest retains every original member path, byte hash, size
and mode; the compression settings and prior compressed-stream identity are
explicit. Every member was read back in full. `PASS_ARCHIVE_READBACK_ONLY`
establishes archive integrity and preserves the separate failed execution
status.

From the repository root, verify without extracting or executing contents:

```sh
python3 -I -S -B tools/current_runtime/native_integration/archive.py --verify \
  tools/current_runtime/native_view_integration/evidence/enospc-20261207-4686
```

The successor adds larger entry headroom, separate observer storage and a new
capacity observation before each child starts. These checks do not reserve a
filesystem against unrelated concurrent writers. A successful successor must
still execute all 27 required matrices on its own two new cold builds.
