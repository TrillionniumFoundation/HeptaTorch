# F32 whole-tensor sum: scoped original AVX2 cascade dispatch

This delivery contains one HIA function change in the fixed 42cc unified runtime. The complete 113-file candidate passed the original 64-unit source checks in execution 55332. Native compilation, machine reading, and the next training application execution belong to the root agent and are not results of this delivery.

## Observed problem

The original training execution 86442 completed all four cases and 52 observation stages, but its report is `FAIL_ACTUAL_TRAINING_COHORT`. Four F32 `loss.sum()` words differ by one ULP from the already completed, fixed Torch reference 19258. All twelve recorded forward output tensors, including their complete summands and metadata, are identical between those reports. Nine outputs are nonempty and three are empty.

| Case and stage | Original native loss word | Fixed reference loss word |
| --- | --- | --- |
| Cat, iteration 0 | `0x40225b08` | `0x40225b09` |
| Stack, iteration 0 | `0x40a0ff76` | `0x40a0ff77` |
| Stack, iteration 1 | `0x405bc076` | `0x405bc075` |
| Stack, iteration 2 | `0x3fdd82a2` | `0x3fdd82a3` |

Both original complete reports are included unchanged. `RECORDED_NUMERIC_SCOPE.json` records all twelve forward observations and the four differences. This extraction does not execute Torch, the source VM, or a native image. The original report also contains a separate scheduler wire-observer failure, which root is addressing independently.

## Exact source change

The changed function is `reduce` in `scan3920v1_19.hepta`. Its former short F32 sum path already used the original reduction-order helper; longer sums entered a serial left fold. The new branch selects the existing, unchanged `mse_reduce_order_sum` for the already admitted F32 whole-tensor sum (`op == 7`), rank at most four, and dense storage layout. The original short-sum branch remains the first branch. Other operation, dtype, rank, and layout paths retain their original bodies.

The patch adds four blocks and nine assignment instructions, with no function or ABI additions. The original static call list remains a complete prefix; three calls are appended in the new blocks: the existing local word getter, `is_dense`, and `mse_reduce_order_sum`. The same unit gains the exact existing helper's external declaration, bringing its total declarations from 231 to 232. The helper already has a real provider and export in the complete original source. No arithmetic helper is changed.

The helper context includes nine complete original bodies. The fixed upstream `SumKernel.cpp` and its complete license are included at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. That source documents the AVX2 vector-lane, scalar-tail, and cascade reduction structure motivating this dispatch.

This source relationship preserves the other 4,667 function bodies and all 4,668 ABI headers. It does not assert an all-state first-trap equivalence theorem for the new gather order. The motivating observations contain finite ordinary inputs. Complete NaN-payload, signed-zero, arbitrary-size, and other dtype/layout numerical compatibility is not established by this source check alone.

## Fixed identities

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Parent runtime | 16,210,794 | `42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb` |
| Candidate runtime | 16,212,284 | `e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2` |
| Candidate PROFILE | 77,803 | `11d4ba5de88f55bfb9cb208a2e3c9176a2131bfbd321e116a44765b85312b35e` |
| Candidate ENTRY | 11,421 | `9854f5444f7fb3a213892d24676b6158e1833f593efef376f834f6c821a9d52e` |
| Complete source/profile inverse | 1,064,611 | `91a0f13e1e9c795608b973f48dd372cb5fcb69312cb54a7b286b9b7982008e5d` |

The candidate has 4,668 functions, 45,290 blocks, 215,006 assignment instructions, and 64 units. The fixed compiler, linker, original 14 limits, and supervised gate remain unchanged. Four package files change: runtime, unit 19, source manifest, and PROFILE. The other 109 package files remain byte-identical. ENTRY changes only its exact PROFILE binding.

## Actual executions and preservation

| Execution | Observed result | Total child CPU | Wall |
| --- | --- | ---: | ---: |
| 10578, patch producer | Source-only patch PASS | 5.671628 s | 5.925687 s |
| 55332, complete source constructor | Original parent and candidate 64-unit source gates PASS | 9.332012 s | 9.995960 s |
| Restorer v1 | FAIL before package writes: expected 112 entries directly in `PROFILE.files` | 0.092829 s | 0.098730 s |
| 8622, restorer v2 | All 113 reconstructed files and ENTRY byte-exact PASS | 1.297939 s | 1.300356 s |

Every listed execution has its original request, stdout, stderr, worker report where emitted, and terminal record. The limits are the unchanged 10 CPU seconds, 15 worker wall seconds, 20 supervisor wall seconds, 256 MiB address space, and nice 19. The observed terminal records report double EOF, wait completion, and no timeout. No aggregate cgroup qualification is claimed.

The constructor had not been dispatched during an earlier connection failure. Execution 55332 used root's independently restored parent package, rather than assuming the lost physical directory still existed. Original physical identities are retained only in their raw report files; the install ledger references those exact raw files and does not copy their nanosecond values through JavaScript numbers.

Restorer v1's refusal is preserved. Its correction explicitly combines the original 110 production entries with the separately declared builder and stack inspector, exactly as the original ENTRY does. The five complete edits and the whole before/after restorer text are in `COMPLETE_RESTORER_RELATION.json`. This correction changes no HIA source, source-gate result, or resource limit.

## Reproduction

`MAKE_PATCH.py` is the original executed producer, retaining its original physical source path. `PREPARE_COMPLETE113.py` takes explicit parent package, ENTRY, patch, patch SHA-256, and fresh output arguments. Its complete derivation from the previous fixed constructor is included.

`RESTORE_COMPLETE113.v2.py` provides path-independent restoration from an exact complete 42cc parent package and `actual-source-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json`. It checks the entire parent population and pins, applies the single full-body runtime edit and exact unit import edit, restores literal manifest/PROFILE/ENTRY, and reads every parent and candidate file again. It neither compiles nor grants a new source qualification.

The original source-qualified candidate is at `/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package`. Its unique changed members, ENTRY, complete inverse, report, and copy receipt have persistent copies under this delivery's `actual-source-v1`. The independent byte-restored copy is at `/tmp/heptatorch-precision-f32-sum-order-v1/portable-readback-v2/package`. These paths identify distinct physical executions; their source content matches.

Root owns the next single native build and training regression. The original failed native report remains failed and is not rewritten or promoted by any source-only result here.
