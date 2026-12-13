# Inactive functional masked_scatter161 HIA draft

This is a new, unexecuted layer over the exact frozen 1467 source. It does not establish SOURCE, compiler, Torch, native, resource, derivative, full-schema, or default-runtime qualification.

The public 64-byte record is [161, 1, 1, self_handle, mask_handle, source_handle, 0, 0]. The reply is the existing 32-byte status/result form with opcode161. The complete old command is renamed and delegated for every other opcode. The new command resolves all three public handles before the tensor helper; no legacy operation body is modified.

The proposed domain is CPU detached noAD tensors, ranks 0 through64, public dtype codes0/1/2/4/5/6, Bool mask, and equal self/source dtype. Existing rankN descriptor validation retains dimension, numel, storage, offset, geometry-hold and alias bounds. Broadcast self+mask shapes determine the result. The source is consumed in its own logical C order, independently of its shape/strides; excess source values are ignored, while too few values produce a shape error. The result has fresh canonical C geometry and independent Tensor/Storage/Version. No out/in-place form, autograd, promotion, device extension, negative-stride, or full upstream schema is claimed.

The implementation first constructs checked broadcast geometry, counts mask selections without an intermediate truth Tensor, and checks source length before allocating the result. After all allocations, input caches are rebuilt before any data copy. Three input Storage or Version identities may coincide; the output identities must differ from all three. Output shape, strides, dtype, count, byte extent, zero offset, detached metadata, and initial allocator version are checked, including empty outputs. All geometry and descriptor ownership use the original parent helpers. Success releases scratch exactly once. Failure cleanup belongs to the existing public step's whole-Owner trial rollback; this draft does not claim direct helper cleanup or that a particular allocation failure point has been observed.

## Provisional semantic choices awaiting the independent fixed wheel

The current fill copies unselected self raw words exactly, normalizes selected Bool source words by zero/nonzero, and copies nonBool words unchanged. The tensor helper bumps the newly allocated output Version once. These are EXPLICIT INACTIVE HYPOTHESES, not observed expectations. The independent161 reference must determine C-clone behavior for noncanonical Bool self values across broadcast/noncontiguous layouts, source.contiguous behavior, and initial Version for ordinary, all-false and empty outputs. Any necessary correction will use a new complete body revision with an exact inverse to this inactive draft; no observation may be removed or rewritten to match this draft.

## Verification performed here

Only a JavaScript static text verifier ran: complete block-local definitions, function-wide SSA uniqueness, branch argument types/counts, call arity/types, maximum16 parameters, and no repeated mutbuf argument within a call. It is not the fixed HIA parser/compiler/interpreter. Whole candidate reconstruction and inverse reproduce all 4,786,676 parent bytes; all1466 non-command functions are byte-identical. The candidate has1475 complete functions. No H job was launched.
