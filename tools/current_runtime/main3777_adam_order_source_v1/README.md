# Main3777 Adam and AMSGrad operation-order successor

This source successor applies the existing complete five-instruction edit sequence to each of `owned_adam_element` and `owned_amsgrad_element4` in the fully composed main3777 source. The exact baseline is 12,194,906 bytes / `038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42`. Both baseline function bodies are byte-identical to the original prerequisites in the frozen main-branch nine-file Adam patch.

The successor is **12,195,074 bytes / `c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53`**. It retains 3,777 functions, changes exactly two complete bodies and preserves every byte of the other 3,775. Both whole-runtime and whole-unit inverse reconstruction restore the exact predecessor. Function signatures, gradient/moment prefixes, denominator computation, ownership, Saved behavior, dispatch and original scalar-power behavior are unchanged.

The update computes the F32 learning-rate/bias-correction scalar before multiplying the raw first moment, then uses the signed addcdiv-style addition. The prior tail divided the first moment before multiplying the learning rate. Those orders can round differently. The complete unchanged nine-file patch, including its original3700 contract and four historical corruption controls, is retained under `patch/`. Its earlier image qualifications remain bound to their original sources.

## Complete source verification

The deterministic JavaScript composition rechecks the full predecessor identity and every original body fact, reproduces all ten exact tail edits and both whole inverses, checks all current call providers and arities, and reconstructs the complete acyclic call graph and original topological order. The completed root run passed 116,380 scoped source predicates.

All 61 original core groups and both support modules remain in their original order. Both changes occur in `main_saved6_3777_v1_38`. That unit grows by 168 bytes to 219,934 bytes / `aac389705857cbc3fa694c499bbf89ebec9840eb2179c5e6724ef2eb852d5523`; it contains 65 functions, 3,090 instructions, 702 blocks and 203 signatures under the original budgets. Its required `negf`, `addf` and `subf` imports already exist. The other 62 complete unit files remain unchanged.

The new core has 40,065 blocks, 171,458 instructions and 42,147 call sites. Including support modules, the source has 42,252 calls and predicts 38,028 external calls. The old strict source gate `external_calls < 32768` remains false. The already separately qualified streamed linker is the integration prerequisite; this source composition does not establish new object or runtime image identities.

## Delivery and remaining execution

The complete source is split into five ordered pieces in `source/`; their exact byte offsets and identities are in `source-index.json`. The complete candidate manifest, actual body facts, complete two-body composition report, fixed patch and all 63 unit paths are preserved. The unchanged units reuse their already published immutable Git blobs.

The next source stage must execute the original main3777 ancestor producer, the original complete parser, block/SSA and call checks, the original nine-file patch controls, and the 63-unit check-only builder on this successor. The two fresh native builds and the original complete 16-case / 128-cycle / 3,104-snapshot Adam comparison must then execute on the new image. The current3777 queued run keeps its original source identity. The canonical source manifest, verifier registry and full-rewrite ledger remain unchanged.

The composition performed here executed JavaScript source analysis. It did not execute Python, a compiler, linker, HIA VM, native tensor code or Torch. Full rewrite status remains HOLD.
