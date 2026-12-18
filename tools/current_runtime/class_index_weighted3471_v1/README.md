# Class-index weighted CPU F32 NLL and cross entropy

This successor adds a real class-weighted NLL forward and input VJP, and CE through the existing logarithmic softmax graph. It is based on the complete qualified joint3471 source. The source stage actually passed all 3,483 original SSA checks, complete dense parsing, call ABI/DAG validation, the whole parent inverse, and 15 corruption controls. Native compilation and numerical qualification remain pending.

The weighted public record is `(opcode, 2, input, target, reduction, ignore_index, weight, 0)`, with opcode 63270 for NLL or 63271 for CE. The weight is a nonzero public F32 handle, rank one with C elements and requires_grad false. Input rank is one or two; targets are scalar/vector I64. Valid ordinary weight strides and offsets are represented in the original Saved storage/version record. Version one uses the complete unchanged original wire path. The original version-two missing-weight refusal stays a refusal.

The weighted reduced path maintains independent eight-level loss and total-weight cascades in HIA, preserving each original CPU accumulation order and the sixteen-argument native ABI. All generic floating-point functions, logarithmic softmax, original probability-target path, normal Tensor ownership, and release functions remain unchanged. Only the three CE-specific wire/backward/check dispatch functions have whole-body aliases and replacements.

The first numerical gate will retain all original 203 cases and 12 refusals, and add an independently frozen weighted reference matrix. Existing parent results do not qualify this candidate. Label smoothing and weighted probability targets are separate missing contracts. This is not a full PyTorch rewrite claim.

Run source generation with `python3 -I -S -B compose.py --parent PARENT3471 --output NEW_DIRECTORY`. The source lock freezes all eleven consumed files, including the complete original parent source proof. The parent producer itself is not rerun by this source-stage entry point; its full source bytes and proof are pinned.
