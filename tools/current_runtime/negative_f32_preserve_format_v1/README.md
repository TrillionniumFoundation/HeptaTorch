# F32 Neg preserve-format source layer

This independent layer uses the frozen common1217 source 00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084 and produces d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede. The existing ordinary command 3, unary selector 6, and graph operation 6 remain the public Neg route. This is a source component; no cold build or native execution is claimed.

## Implementation

Three complete original functions change: unary, to_original_incoming_describe, and scalar_previous_incoming_mark_preserve_targets. Two current-parent dispatchers are retained as complete renamed aliases. The two added computational functions implement Neg forward allocation and incoming-gradient layout. All 1,214 other original functions, including the existing back_unary and negf word arithmetic, remain byte-identical. The candidate contains 1,221 functions; this is a source count, not an API coverage count.

F32 forward flips the IEEE sign bit and uses the existing actual HIA TensorIterator-compatible pointwise layout selection with the input supplied twice. Incoming-gradient allocation uses the incoming seed's own dimension order and compacts non-dense geometry. Backward numerical operations retain the original grad.neg() path. The graph 6 preservation marker is ORed with the complete old membership expression, including graphs 82 and 83, before backward workspace allocation. All original liveness, epoch, empty, parent and error-order checks remain byte-identical.

Every non-F32 case invokes the complete original unary dispatcher. This layer does not modify the independent Softmin no-grad private Neg implementation or add a general autograd.grad API.

## Evidence and boundaries

The original transposed Neg forward and diamond gradient failures remain in the unchanged 250-case targeted-gradient census. The first layout repair also exposed missing preallocation for single-edge non-C Neg; its source and complete HIA trial are retained. V2 adds only the explicit graph 6 marker. Original and current full-function and whole-parent inverses are recorded.

The fixed Neg reference contains all 290 cases and 870 direct-gradient observations, with rank 0–4, permutations, holes, zero strides, empty tensors, signed zero, subnormal, infinity and NaN bit patterns. It retains the exact locked oracle, 11 provenance checks, and 12,567 installed members before and after. Model outcomes are separate immutable reports. The whole-entry model uses the independent bounded wire142 prototype as an observer; that prototype is not included in this standalone component. Unsupported cases in the 250-case study are counted separately from reference-equivalent outcomes.

Source controls perform complete-source corruption rejection, complete original parser/SSA checks and exact parent restoration. The source verifier recursively binds all physical source inputs and returns the complete canonical original800 byte string. No source/model result is native qualification or general PyTorch compatibility.

The immutable Neg full-entry model completed all 290 cases and 870 rounds (6,976 forward and 20,928 direct-gradient words). The separate 250-case targeted-gradient study recorded 457 numerical equivalents, 143 matching original Saved failures, and 400 explicit unsupported rejections. It does not claim that those 400 rounds are numerically supported. The source component excludes wire142; the model's exact larger aggregate and its complete inverse are retained separately. The three execution-framework files retain whole original bytes through an explicit inverse; compiler preflight creates relocatable objects only, with no linking or runtime execution.
