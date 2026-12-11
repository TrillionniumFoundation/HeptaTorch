# Expm1 F32: source implementation and actual source validation

This independent component implements a bounded out-of-place F32 Expm1 operation and its first backward formula in HIA. The wire operation is command 3, selector 65561; its graph operation is 82. These identifiers were unused in the inspected parent and current aggregate. Any later composition must repeat the complete selector and graph census.

The frozen source is c3885f106d3e7e422d48cd87587b8cc3ce7a32bbeede629135727d06ec78a3bf. It contains 1104 actual HIA functions: the complete CELU1095 parent plus nine functions, with five existing integration bodies replaced through exact inverse transformations. The function count is a source inventory, not a count of completed PyTorch APIs.

## Implementation

The forward word calls the inherited vector Sleef Expm1 path for every length, including partial vector tails. The pinned PyTorch UnaryOpsKernel, vml, vec256 and functional sources select this same vector path; the MKL Expm1 specialization is disabled in the pinned vml source. The full original upstream files are retained with their notices.

The backward calculation uses the saved, rounded output: first F32(result + 1), then F32(seed * coefficient). It does not recompute exp(input). Output-Saved membership is explicitly extended for graph 82, while input-Saved membership remains unchanged. The input view is refreshed before creating the forward graph. Actual tensor allocation, layout selection and gradient routes are inherited through complete recorded function derivations. Scalar and SIMD NaN precedence, signed zero, cancellation to a rounded output of -1, and overflow remain subjects of the frozen numerical study.

## Actual completed checks

The source preflight job 1a2628d6642-10ced-5d13 completed with authoritative exit 0, complete durable stdout and stderr, and no timeout or cancellation.

- Complete candidate reconstruction and byte-for-byte reversal to the frozen CELU1095 parent, followed by the complete inherited original800 source chain.
- The original generic HIA parser, with its unchanged maximum of 16 parameters.
- Global SSA uniqueness and 148 call interfaces across all 14 changed or added bodies.
- All 247 deliberately corrupted complete candidates, including 197 inherited CELU mutations and 50 Expm1 mutations, rejected by both production source readers: 494 actual refusals.
- All 672 shared graph membership cases and unchanged original input-Saved predicates.
- Complete inverse reconstruction of four tensor, backward, layout and priority template functions.

The full source proof, the complete parent and candidate aggregates, all 796 bound source inputs, every preflight log and receipt, and the unabridged control report are in the accompanying lossless archive. The restore program verifies every byte, mode and original path record, and creates independent regular single-link files.

## Pending qualification and API scope

No compiler, linker, cold build or native Expm1 execution has been performed for this component. No historical numerical qualification is transferred.

A separate candidate-independent corpus was frozen before its fixed-reference run: 6394 main cases, including 6321 backward cases, 88072 forward F32 words and 86421 direct-gradient words, plus 42 Saved-result and repeat-backward reference cases. That reference and the integer-HIA numerical/layout model are separate ongoing work; this source publication grants neither numerical nor native qualification.

This component does not close the whole PyTorch rewrite. Frontend schema binding, in-place and out variants, foreach variants, other dtypes/devices, higher derivatives, complete native lifetime/resource gates and all inherited regressions remain outside this source-only claim.

## Source and license provenance

The new math entry points call the frozen CELU/ELU integer HIA helpers without rewriting their arithmetic bodies. Their complete SLEEF/glibc source and license material remains in the inherited source closure. Included PyTorch sources retain their original copyright and license headers. This module does not change or replace any inherited license.

The target PyTorch revision and the actual locked oracle revision are distinct. The inspected Expm1 kernel/vector/derivative files agree at those two revisions; that local observation is not a claim that their complete APIs or numerical behavior are equivalent.
