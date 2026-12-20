# Native contiguous F64 reshape: isolated candidate

The new native candidate fixes the tracked-F64 leaf reshape refusal exposed by
the Python `Tensor.flatten` increment. The unchanged flatten suite now passes
**46/46**, and the unchanged shape suite passes **68/68**. A new focused suite
records **19/20**: explicitly releasing a clone with a live tracked view still
returns status 9. That retained limitation prevents an all-pass claim for the
focused suite.

This is a separate source and executable. It inherits no source33, original35,
owner-proof, numerical, or default-image qualification from the 3951 basis.
Default 3844/HTOPT067 and full-contract HOLD remain unchanged. No test in this
increment executes Torch; any separately retained oracle observations have their
own execution and provenance scope.

## Exact identities

| Artifact | SHA-256 | Bytes |
|---|---|---:|
| Frozen basis runtime source | `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` | 11,882,484 |
| New runtime source | `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53` | See complete manifest |
| New source manifest | `e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052` | 8,459 |
| Frozen basis executable | `866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac` | 13,795,328 |
| New executable | `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b` | 13,803,520 |
| New build receipt | `162dcdae8b27c9885743526cd6828bdd89301d40880844ef0a36631f4d95d5aa` | 47,598 |

The source change replaces only `to_command` and `shape_alias`, and adds
`f64reshape_alias_v1`. The complete inverse restores the exact old runtime.
The projected function count is 3,748, one more than the basis. Only units 26 and
27 change; all other unit bytes are exact. The portable materializer actually
reconstructed all 33 candidate source/manifest files with exact hashes.

## Actual execution

| Run | Outcome | Sessions / frames | Termination |
|---|---|---|---|
| Complete cold build | Build only PASS | 31 compiler processes + 1 linker | All exit 0, both EOF, empty stderr |
| Unchanged flatten46 | 46 PASS / 0 FAIL | 46 / 704 | All clean native closes |
| Unchanged shape68 | 68 PASS / 0 FAIL | 68 / 1,634 | All clean native closes |
| Focused F64 suite | 19 PASS / 1 FAIL | 20 / 381 | 19 clean; failed clone release case has exit -15 |
| Ordinary release observations | Recorded, not numerical PASS | 4 / 55 | All clean native closes |

The cold build took 75.301169684 seconds. Its status remains
`PASS_NATIVE_BUILD_ONLY`; functional results are separate records. All input
snapshots remained byte-identical. Compilation reused no object. The exact
frozen compiler, linker, builder, and stack inspector are preserved.

The existing flatten runner remains SHA-256
`eeb4fbdce0879756be0671a51d53220c8e0908a44ea8a8f37df96b6b3e478d03`.
The existing shape runner remains
`4a4c7b6eacb31891b69154f27bd76ff8dbccb0d35e01d5dd570e34b4c39489bf`.
The executed focused suite is
`c0db8b0977afa47f899922a4984cbe6d41f39a8bb92f90aa3146dceec08c7364`.

## Resource checks

The exact existing 14 build limits were enforced. Source imports and actual ELF
relocations agree for every object: external calls increased from 32,382 to
32,403, below the 32,768 limit with 365 remaining. Unit 26 changed from 1,344 to
1,363 external calls; unit 27 changed from 1,364 to 1,366.

| Measured resource | Actual maximum / total | Existing limit |
|---|---:|---:|
| Unit source bytes | 570,645 | 1,048,576 |
| Unit object bytes | 1,033,640 | 1,048,576 |
| Functions including imports per unit | 256 | 256 |
| Blocks per unit | 2,560 | 2,560 |
| Instructions per unit | 8,010 | 8,192 |
| Objects | 31 | 64 |
| Link request bytes | 17,188,396 | 33,554,432 |
| Executable bytes | 13,803,520 | 16,777,216 |
| Maximum stack path | 359,344 | 8,384,512 |
| Stack path plus 4,096 reserve | 363,440 | 8,388,608 |

`resources.json` retains all per-unit hashes and measured call counts. The fixed
inspector rechecked every object and reproduced the build's exact stack result.

## Retained failure and controls

The focused `clone-parent-release` case reaches its reshape successfully, checks
forward values and alias metadata, then fails on `parent.release()` with native
status 9. Its original 15-frame trace has `clean_eof=false`, `exit_code=-15`, and
`binary_after=null`. These facts have not been replaced by the later clean
observation sessions.

The four controls show: old-image clone-only release succeeds; old-image
clone/as_strided release refuses with status 9; new-image clone/as_strided and
clone/reshape releases refuse identically. In the latter three, catching the
refusal leaves values readable, backward produces exact gradient 1..6, and audit
and native close succeed. This supports the narrow conclusion that the explicit
clone release limitation predates this reshape increment.

## Complete restoration

```sh
python -I -S -B reports/f64_contiguous_leaf_reshape_v1/restore.py \
  --output NEW_RESTORATION_DIRECTORY
```

The complete archive contains every frozen build input, candidate source unit,
compiled object, link request, executable, process stdout/stderr, actual test
source, request/response frame, successful and failed terminal receipt, source
materialization output, and verification script. The archive manifest binds
every member's full bytes and mode. Restoration verifies the entire compressed
stream, tar, membership, bytes, and modes before reporting restoration success.
Restoration does not execute native code or transfer numerical qualification.
