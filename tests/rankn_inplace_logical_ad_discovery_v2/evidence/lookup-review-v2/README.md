# Actual grad-input admission review

This is a complete source capture and static review of the actual 2,788-function grad-forward source `c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c`. It adds no runtime qualification and changes no production source.

The 40-body capture preserves the actual descriptor wrappers. The 166-body capture follows every native call from the current descriptor validator, public lookup, Version increment preflight, geometry counter and in-place command; it has no unresolved callees. The descriptor validator's own complete closure contains 141 functions. Every captured complete function and call set was rehashed before this publication.

The actual status-7 blocker is the old no-gradient views admission. A private action-1/four-float/requires-grad branch can retain the complete current descriptor validator without invoking that incompatible old scope gate. The public handle and complete geometry/Storage/Version checks remain required. Repeating an in-place mutation must not call a saved-tensor backward validator: the existing live/read-only guards permit a counter to increase, while saved-tensor failures remain the backward engine's responsibility.

The original views gate is not described as redundant. It also rejects graph history and has a distinct Half/BFloat16 momentum domain. Low-rank geometry does not prove arbitrary graph semantics. Actual native before/after Owner comparisons, original graph/gradient state preservation and unchanged backward refusals remain separate obligations.

The first complete-closure capture launch was unobserved and later explicitly future-fenced, retaining historical outcome unknown. The second source-only capture actually exited zero with both streams at EOF and empty stderr. A binary-read schema refusal and one SSH transport error are retained alongside the successful immutable chunk identities; they are not numerical failures. No Torch or native execution was performed for this review.
