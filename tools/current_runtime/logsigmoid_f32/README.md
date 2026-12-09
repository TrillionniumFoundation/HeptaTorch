# Native F32 LogSigmoid over fixed 1020

This package implements command 3 selector **65550** and first-order graph operation **71** as a native HIA successor of the fixed 1020-function runtime. The projection changes five complete original function bodies, preserves the other 1,015 bodies byte for byte, and appends nine function roles, producing **1,029 functions**. The two prior dispatch bodies are retained as exact aliases.

The package is a source checkpoint. Its source seal, two cold builds, strict numerical matrix, lifecycle/resource gates, and independent capture readers each require their own executed evidence. Source inspection and results from other operators do not establish a numerical PASS for this operator. Full PyTorch replacement remains incomplete.

## Exact mathematics and saved state

Both the forward result and private buffer are allocated with the existing contiguous tensor constructor. Every logical element, including short tails, takes the vector-phase math path: `buffer=exp(-abs(input))`, then `minimum(input,0)-log1p(buffer)`. The parent's scalar functions and vector negative exponential remain unchanged.

The backward evaluates `(max_deriv-sign*(buffer/(1+buffer)))*incoming` in the pinned operation order. It consumes the original input, the real forward buffer, and the incoming gradient. The buffer has requires-grad zero. Graph71 records it as the ordinary second parent and explicitly saves its storage/version in slot288; slot280 saves the input. It receives no invented public ownership token and no extra initial node release.

The existing command-finalization, saved-release and graph-edge-release machinery owns the buffer lifetime. The projection binds the complete inherited function identities listed in `ownership-contract.json`. Releasing a non-gradient parent still releases its node reference, and the saved buffer's storage/version are independent of its unpublished tensor row. Original transaction rollback handles allocations and saved state; all new failure and recovery behavior must be exercised by resource gates.

## Contribution layout

Forward outputs are always contiguous. The backward result is allocated like the incoming gradient with Preserve memory format. Empty and non-overlapping dense inputs retain every incoming stride, including arbitrary singleton strides, while new owned storage has offset zero.

Non-dense inputs use the pinned single-input `infer_dense_strides` order. The HIA insertion algorithm starts with reversed axes. A zero-stride comparison is ambiguous: scanning continues without changing the current insertion position. A positive comparison swaps positions and updates that position; a negative comparison stops. Equal strides use the pinned size comparison. Only dimensions larger than one increase the output stride product.

The graph71 incoming-description hook records this actual owned layout, and the preallocation hook preserves the target storage before backward. Both extend existing predicates without changing the other graph operations.

## Frozen 2,376-case matrix

`cases.py` is fixed at SHA256 `69ca27a15dcf8a23c8ac7b14638f764e9a540cbf6abf958d9deaf4fe2a53944b`: 2,376 cases, 1,192 backward cases and 928 direct-leaf cases. It retains all 720 original ELU geometry rows with both requires-grad settings, then covers direct leaves, vector/tail lengths, finite underflow boundaries, signed zeros, infinities, signaling/quiet NaNs, and eight overlap/cancellation inputs. Direct leaves must remain direct leaves in the observer.

The acceptance policy was declared before LogSigmoid native execution. Ordinary finite values use relative 2e-6 plus absolute 2e-7. NaN class, infinity sign, zero classification in both directions, zero sign, and complete metadata are separate exact requirements. A nonzero reference cannot pass as native zero through the finite absolute tolerance. NaN payload bitwise identity is not promised.

Every Torch output, root gradient, retained contribution, metadata record and resource before/after/recovery reference must be captured as original bytes during the producer. Independent readers must check all saved references, all native transport frames, whole Owner states, complete custody, and the entire file closure. No source-only counter substitutes for those runs.

## Source and cold-build gates

`project.py` requires the complete fixed parent SHA, performs a complete inverse to1020, and delegates the retained original source chain back to800. It binds all original and new source bytes. The two-cold driver is an exact whole-file derivation of the original1020 driver: only component names, schemas and the function count change; every original tool-process and physical-artifact assertion is retained.

`source_controls.py` sends26 complete corrupted candidates to both production source entry points and a changed parent to production admission, for27 source corruptions and53 required refusals. These are source controls, with their own actual result required. The numerical matrix and resources remain separate gates.

See `oracle-contract.json`, `primary-source-pins.json` and `ownership-contract.json` for the frozen primary-source, numerical and lifetime contracts.
