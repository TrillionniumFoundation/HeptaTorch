# Native F32 LogSigmoid: implementation checkpoint

This directory begins an independent native successor of the fixed 1020-function Softplus CPU runtime. Command 3 selector **65550** and graph operation **71** are assigned to LogSigmoid. The current checkpoint contains the frozen input generator, the predeclared comparison contract, primary layout sources, and three HIA numerical primitives.

**Status: source checkpoint only.** The new operator has not been integrated into dispatch, source-sealed, cold-built, or numerically qualified. Saved-buffer ownership, version checking, transaction rollback, incoming contribution metadata, lifecycle/resource gates, and complete independent physical replay remain required. No parent or other operator's numerical PASS is transferred.

## Frozen matrix and comparison

The input generator is fixed at 2,376 cases, including 1,192 backward cases. It retains all 720 ELU geometry rows with both requires-grad settings, then adds direct leaves, vector/tail lengths, finite underflow boundaries, signed zeros, infinities, signaling/quiet NaNs, and eight overlap/cancellation inputs. Direct leaves remain direct leaves in the eventual observer.

The strict reference is the existing pinned CPU Torch build at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The finite tolerance is declared before LogSigmoid native execution: relative 2e-6 plus absolute 2e-7. NaN class, infinity sign, zero classification in both directions, zero sign, and metadata are separate exact requirements. A nonzero reference cannot pass as native zero merely because the finite absolute tolerance is larger.

Every original Torch result, root gradient, retained contribution, metadata record, and resource before/after/recovery reference must be persisted as original bytes during capture. The later reader must inspect the complete capture closure and independently replay the asserted results.

## Native mathematics and layout

The pinned CPU forward allocates a contiguous result and a contiguous buffer, and runs vector mathematics for every lane, including padded-vector tails. The primitives implement `buffer=exp(-abs(input))`, followed by `minimum(input,0)-log1p(buffer)`, using the parent's explicit vector-phase functions. These primitive sources are not yet evidence of runtime support.

The backward consumes saved input, saved buffer, and incoming gradient in that order. Its output is preallocated with `empty_like(incoming)`. Empty and non-overlapping dense inputs preserve every incoming stride, including arbitrary singleton strides; the new output has storage offset zero. Non-dense inputs use the pinned single-input `infer_dense_strides` insertion procedure. Ambiguous stride comparisons continue scanning earlier axes without changing the current insertion index.

The implementation must use real saved buffer storage and complete the corresponding ownership paths before qualification. The fixed parent's complete-byte inverse, all previous source bodies outside the declared changes, and the original reference custody requirements remain mandatory.

See `oracle-contract.json` for the frozen acceptance rules and `primary-source-pins.json` for complete primary-source identities.
