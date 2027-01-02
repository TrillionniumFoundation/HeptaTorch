# D7 fixed F32 sum boundaries: complete new native regression

All 36 predeclared ordinary Tensor cases and all 108 observations passed on the new unified D7 source and image. The three original Torch reference reports were read in full; Torch was not run again. The original D5 run 78977 remains a failure with its four broadcast-output differences and one mean-gradient version difference intact.

## Exact executable and client

The runtime is 16,237,479 bytes with SHA256 `240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7`; it contains 4,671 functions, 45,335 blocks, 215,204 instructions and 64 source units. Root independently produced the new native65 and complete MACHINE64 results. The image is 16,384,000 bytes with SHA256 `dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4`. The complete binding and the actual 27,476 imported-call machine report are included as exact input files in every capsule.

These runs use the root-selected b7 unified client16, manifest SHA256 `b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d`. Fifteen complete client files are identical to the original D5 sum client. The remaining scheduler file adds `ConstantLR`; every old class and function is AST-identical. The full old/new scheduler texts, input records and request-preparer inverse are preserved in `COMPLETE_CLIENT_CONTROL_RELATION.json`. The earlier prepared D7 binding to the D5 client is retained but was never used to start a native request.

## Actual new executions

| Cohort | Session | Cases / observations | Raw frames | Successful public53 | Wait-accounted CPU | Outer wall | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Short/vector boundaries | 52454 | 20 / 60 | 1,960 | 60 | 5.510557 s | 6.091887 s | PASS |
| Layout and neighboring reductions | 50496 | 12 / 36 | 1,217 | 36 | 3.542873 s | 3.712165 s | PASS |
| Long/vector boundaries | 29568 | 4 / 12 | 395 | 12 | 6.400254 s | 6.600345 s | PASS |

All three terminal records have exit code zero, actual stdout/stderr EOF, completed descendant cleanup, zero automatic retries and the unchanged original 90 CPU / 120 worker wall / 150 outer wall / 2 GiB address-space / nice19 limits. This is a local bounded diagnostic; no aggregate cgroup qualification is claimed.

The comparisons preserve the original exact types and complete logical/storage bit strings, shape, strides, rank, count, storage offset and size, requires-grad/is-leaf flags, versions, and base/input alias relationship. Initial, forward and backward observations are all present. Each case contains one actual native reduction, one actual backward and three successful public53 calls. Raw request/response streams and their exact associations remain complete.

The fixed N boundaries include 0, 1, 7/8/9, 15/16/17, 31/32/33, 63/64/65, 511/512/513 and 8191/8192/8193. The original cases also include finite cancellation, mixed magnitudes, signed zero, subnormal values, dense permutations, size-one axes, storage offsets, gapped/broadcast layouts and the original mean/F64 neighbors. No case or oracle was added, removed or relaxed in this regression.

## Original failures now resolved in this identity

Case 30 is the F32 `[4,8]` view with strides `[0,1]` and offset 2. Both new output observations have raw bytes `00008040` (F32 4.0), equal to the unchanged Torch reference; the original D5 result was `0000803f` (F32 1.0). Complete backward words and every other field also match.

Case 31 is F32 mean of length 33. The new base-gradient version is zero, matching the unchanged reference. All output and gradient bit strings remain equal. The complete three-stage comparisons for both cases contain zero differences.

The broadcast source patch and the independent mean version patch were combined before the new native build. This finite regression does not assert all arbitrary F32 geometries, unsupported dtypes, damaged Owner inputs, malformed wire inputs or a global first-trap theorem.

## Exact source/control relationships

`COMPLETE_CONTROL_RELATION.json` contains the full original and new worker and supervisor-wrapper texts. Only the exact source/image identities, schema identities and actual imported-call census change. All worker functions except identity checks in `main` remain AST-identical, including `run_case`, complete snapshots, recursive bit/type comparison and raw-frame association. `SUM_COMMON.py`, the original native helpers and supervisor v3 remain unchanged.

The original plan, all three complete fixed reference reports, actual source/image binding, MACHINE report and all 16 client files are included in the three capsules. The large source113 and native65/object/image closures remain in root's separately frozen original build custody; no prior image's application result is inherited here.

## Complete custody and portable restoration

Each native cohort was captured immediately after its real terminal, under the unchanged 30 CPU / 45 wall / 256 MiB custody limits. Complete `INDEX.json` and `MEMBERS.json` were frozen before transporting every capsule piece.

| Capsule | Original files | Original bytes | ZIP members | Complete transport pieces |
| --- | ---: | ---: | ---: | ---: |
| Short | 187 | 5,551,400 | 188 | 5 |
| Layout | 131 | 4,027,287 | 132 | 5 |
| Long | 76 | 20,626,601 | 77 | 5 |

All 394 original-file occurrences (30,205,288 bytes), all three ZIPs and all 15 transport pieces are complete. Whole Git readback was performed for each delivered text piece. The portable `RESTORE_SUM36.py` then rebuilt every ZIP from those pieces, checked every member's CRC, complete length, SHA256 and Git blob hash, and restored all originals to a fresh physical directory. Its actual 30/45/256 execution passed in 0.604711 CPU seconds / 0.619536 wall seconds. The full `RESTORE_REPORT.json` records fresh physical identities as decimal strings; it does not inherit old inode or nanosecond fields.

To restore after installing this delivery directory, supply the exact three index pins:

```sh
python3 -I -B RESTORE_SUM36.py \
  --short custody-short/INDEX.json --short-sha256 a64246329252e878690f62b8d3a486070caf2b3ff056e6585481c7fff6796ffe \
  --layout custody-layout/INDEX.json --layout-sha256 187695b5fd9a5ee130e6d0279a9130eab76a80eb35a4cd1cc49f267c0a773b11 \
  --long custody-long/INDEX.json --long-sha256 e0b4f0ad653bf44d486f90a363cb2d592cf247f531b8d81f5ae4bf25f72fa26f \
  --output /absolute/new/restore-directory
```

Restoration reads data only. It does not import or execute recovered client, source, model, reference or native code. All original execution status remains tied to its original identity, including the earlier D5 failures and that earlier archive's missing original tail.
