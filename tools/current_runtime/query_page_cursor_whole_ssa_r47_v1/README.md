# Descriptor page cursor: complete HIA function model

This candidate replaces repeated descriptor-page address calculation inside `native_f32_graph_external_owner_r46_v1` with an encoded page cursor. It retains the complete original historical-descriptor scan, lease counting, error order, allocation behavior and terminal audit. It adds **no function or import signature** and retains **115 HIA instructions**; the function has 18 blocks instead of 15.

The cursor advances by 672 bytes within a page and refreshes the existing page lookup at each visited 256-descriptor boundary, after the original extent check. It never prefetches an unvisited next page. All original and candidate function bytes and the complete 12-edit forward/inverse derivation are included under [source-draft](source-draft).

## Actual complete-function model

The frozen SSA controller passed in **7.961886111 seconds**, with no compiler or native process started.

| Original evidence population | Actual result |
| --- | ---: |
| Complete entry-to-result function cases | 67 |
| Complete maximum-extent descriptor scan | 65,535 descriptors |
| Exact page-tail continuations from real SSA checkpoints | 256 |
| Actual reader SSA / byte-summary comparisons | 822 |
| Original inline descriptor pointer / helper SSA comparisons | 117 |
| Complete original static callee closure | 390 functions |
| Incorrect complete candidate variants detected | 6 |

All 15 original blocks and all 18 candidate blocks were exercised. The paired runs compare the full modeled Owner state, returned value or first trap, descriptor order and original audit values. Actual captured Owner fixtures are checked against all 84 words of every recorded live descriptor. High-bit address and u64-wrap controls are explicitly marked as arithmetic models with virtual extensions where applicable.

The six negative variants remove page refresh, change the stride to 673, read the next page early, change the page size to 512, weaken the enabled-lease audit, or scan the end descriptor. Each produces a detected difference.

The maximum-extent model records **1,577,616** original byte reads and **1,055,384** candidate byte reads, a reduction of **522,232**. This is model execution evidence; native speed has not yet been measured.

## Exact records and next gate

The [complete original model record envelope](model-actual/PAGE_CURSOR_MODEL_DETAILS_EXACT.zlib_base64.json) preserves the existing 612,146-byte zlib stream and decodes to **9,462,833 exact bytes**. Original JSON integers, including large u64 values, were not reformatted. Root independently decoded the entire stream, checked extent/Adler-32 and both complete hashes, and fully fetched all 15 delivered Git blobs.

- [Actual model report](model-actual/REPORT.json)
- [Complete model readback review](model-actual/PAGE_CURSOR_MODEL_READBACK_REVIEW.json)
- [Root review](ROOT_REVIEW.json)
- [Original raw process receipts](model-actual)
- [Full110 preparation controller](preparation-controls/PAGE_CURSOR_PREPARE110.py)

The full110 preparation controller is frozen and reviewed but has not executed at this checkpoint. It will replace exactly the aggregate function, its owning unit27 body and the manifest's corresponding identities/count. All64 source/ABI/call checks, a fresh original65 build, the **16-MiB image limit**, complete machine/stack readback, current SOURCE and original3043 remain required. The preceding image has only 8,192 bytes of headroom, so image admission cannot be inferred from the unchanged HIA instruction count.
