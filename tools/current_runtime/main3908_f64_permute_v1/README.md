# Native permute candidate R3

This isolated candidate exposes Tensor.permute through the existing opcode 116 and extends its F64 implementation to bounded tracked view chains. It changes no canonical Runtime, SOURCE contract, workflow, branch, compiler, or limit.

## Files and replay

`component.json` contains six complete before/after HIA functions, the thirteen exact literal edits, unchanged ABIs, and the one required external declaration with its full provider. `functions.hepta` is the unique complete candidate HIA text. `fixed-input.json` binds six complete physical inputs: SOURCE, unit41, unit54, the parent Runtime, unit08, and unit55.

Evaluate `new Function(build_component_raw)()` to obtain the deterministic builder, then call it with `(input, readWhole, U, gitBlobSha)`. The helper interfaces and exact output identities are recorded in `continuation/f64_permute_v1/source-v1/generation-receipt.json`. The complete outputs are separately physical; there is no need to GET a logical aggregate.

`tools/public_tensor_permute_native_v1/candidate_tensors.py` is a complete Runtime candidate. Its two insertions are preserved with the full parent in `complete-runtime-before-after.json`. It intentionally retains its parent Spec, so it is not an installable successor image.

## Implementation boundary

The four replacements in unit41 are f64permview_source_v1, f64permview_valid_v1, f64permview_relation_v1, and f64permview_accumulate_v1. Unit54 replaces sd_permute_tensor and imports the existing unit08 f64stridedview_unique_v1. Unit55 replaces to_command. There are zero new functions and zero moves. Actual imports and the full main/probe graph must be recomputed before integration.

The existing native dimension loop normalizes negative axes, rejects repeated and out-of-range axes, and constructs the complete shape and stride permutation. Python only validates the request representation and sends opcode 116. It performs no tensor arithmetic, axis normalization, or layout conversion.

F64 rank 0 through 4 is the candidate domain. Plain views keep their full physical geometry, including noncontiguous and overlapping layouts. Tracked operands are limited to at most 256 elements and supported leaf/clone roots or fully validated kind44 chains with a unique direct parent. Field 48 remains the direct autograd parent; field 640 identifies the retained storage root. All ancestor relations, Storage/Version, geometry, and intermediate retention are checked. The original F32 construction remains in its original branch.

The shared source helper accepts only dense kind44 parents; the permute entry alone accepts validated noncontiguous unique parents. The original view function has an earlier is_contiguous guard. The earlier inference that the broad draft helper necessarily made reshape return incorrect values was withdrawn; the complete source and correction are preserved in shared-helper-scope-correction.json.

## Forward admission and corrected blocker

The five-function R2 candidate could not reach its F64 constructor: the complete to_command rejected every F64 opcode except111. R3 admits exactly116 as one additional F64 exception. The original111 exception, half rejection and all other command behavior remain unchanged. The complete blocked component and the peer's actual-text counterexample are preserved.

The entry review contains39 complete HIA bodies, full Python wire/session sources and six relevant Runtime methods. It traces the request through the Owner envelope, trial state, frame validation, family/entry wrappers, predicate routing, payload checks, public capability lookup and publication. Opcode116 does not select opcode57 prepare or opcode142 targeted-error commit. A separate actual-text gate interpreter checked40 input pairs with44 assertions. These are SOURCE and NON_NATIVE findings, not an executed Owner transaction.

## Verification and planned reference

The deterministic builder completed 81 SOURCE checks. The finite actual-text review completed 10,617 typed SSA/ABI/branch checks over the six complete functions and three affected unit declaration sets. The separate five-kernel JavaScript HIA interpreter completed 28 cases and 144 assertions; its allocator, object-table, geometry, gradient-copy, and transaction primitives are explicitly modeled. These results are NON_NATIVE and do not establish allocator or Owner rollback behavior.

`tests/public_tensor_permute_native_v1/case-plan.json` fixes 27 future cases: 22 successes and 5 local refusals, for 54 planned two-cold comparisons against one fixed-Torch collection. It includes negative axes, rank0, empty dimensions, noncontiguous and composed views, offsets, repeated gradients, raw F64 words, and the preserved F32 route. It contains inputs and observation obligations, not generated numerical oracle values. Its future SOURCE/public/image bindings are pending.

Complete fixed PyTorch source identities, relevant full function cuts, and its license are recorded in reference-v1/fixed-torch-source-findings.json. No Python, Torch, compiled HIA, native Owner, or actual new image has run for this candidate.

## Integration

Apply only the six exact replacements to their fixed full beforeimages; add the existing unique helper's unit54 external declaration; recompute the complete module graph. Rebase the two Python insertions onto the chosen current Runtime and regenerate exact SOURCE/native/Spec/admission bindings. Execute the independently frozen reference population through the established private-reference and Owner supervision chain before granting any numerical or public qualification.

The independent peer reports106 SOURCE checks and33 NON_NATIVE controls over the six bodies and fixed support without another confirmed local blocker. Full64 graph integration, compiler/CPython execution, allocator/Owner execution, public identity admission and the fixed-Torch numerical population remain pending. No existing image qualification transfers.
