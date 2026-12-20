# Complete saved-original Adam F32 comparison

The single authorized comparison of the fixed original `f32step16` outputs has completed with `PASS_COMPLETE32_FINITE_PUBLIC12_WIRE_AND_LIFECYCLE_GLOBAL_HOLD`.

| Complete population | Result |
| --- | ---: |
| Cases, in exact order 0–15 and 32–47 | 32 |
| Cycles | 256 |
| Snapshots | 6,336 |
| Exact public fields | 76,032 |
| Frames | 25,456 |
| Original specific-refusal controls | 10 |
| Complete saved originals restored | 227 |
| Original bytes | 26,302,666 |
| Saved original byte parts read | 236 |

The [complete terminal](complete-terminal.json), [complete wrapper and IO history](complete-actual-wrapper.json), and every full case result in `cases/` are retained. All 792 actual immutable-IO events are present: 687 verified original metadata/part reads and 35 distinct created outputs, each with its original not-found probe and complete readback. The new START and complete input precede the first original read. Every complete case result was saved before the next case began. No unknown create outcome remains.

Root's [whole-output review](root-result-review.json) verifies 36 complete saved output documents / 13,028,521 bytes and 821 publication, scope, population and sequencing checks. The [independent review](../main3908_original48_saved672_semantics_v1/finite32-independent-result-review-v1/READY.json) separately inspects all 32 case results, every saved public snapshot and exact logical word, all four stages, all original rejection records and the physical metadata through the existing lossless JSON reader. The [Root metadata-reader correction](root-result-review-parser-correction.json) preserves its first draft failure and complete two-edit repair: use the same lossless parser for original nanosecond integer lexemes. Actual originals and comparison outputs were unchanged.

This is a comparison of complete previously saved native and reference outputs. It performs no new native, CPython or Torch process and does not reacquire an original log or archive. The finite source profile and Root GO are fixed by [3716903d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3716903de6d56a5225d3cde4e6df3c8c60434ba4) and [d8e8c63f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d8e8c63fbb2ace2289c2bb20f59d0798e0bed8e6).

Full source/image/resource/private-environment qualification remains **HOLD**; `actual_native_source_and_image_bound` is false. Private Owner memory, original14 qualification, whole-project acceptance and the canonical current800 default are unchanged. The separate current3908 negation/Autograd CI jobs are not qualified by these original Adam results.
