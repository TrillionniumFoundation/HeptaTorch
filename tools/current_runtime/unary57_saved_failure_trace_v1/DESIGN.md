# Proposed bounded opcode 57 retained-gradient failure prefix

Status: DESIGN FOR REVIEW. No HIA, owners, support, default runtime, or API behavior has been changed by this packet. The source trace is fixed to 049e3e / ffb9. The implementation must be independently derived and checked against the later merged 82f750 / 7ebe basis; no qualification transfers.

## Correction to the earlier rollback explanation

For the two frozen own-output ReLU/sqrt cases, the ordinary F64 backend fails before it creates or accumulates the incoming seed. It is therefore inaccurate to describe their absent output gradient simply as an already-computed gradient lost by the owner rollback.

The exact current order is:

1. Normal public handle, dtype, rank and seed admission selects f64clonejoin_previous_backward.
2. Its preflight block calls f64ad_chain_check.
3. For own kind 5 or 11, that checker reads the output Saved token at D296 and calls graph_saved_check.
4. so_saved_check compares the Saved row's captured counter with the live version row's counter. Its mismatch result 5 is translated to sticky terror 6.
5. The preflight failure edge returns zero. The allocate block containing f64ad_seed and the later retained_accumulate block containing f64binaryad_retain are not reached.
6. The existing owner layer rejects the ordinary error, drops the trial and retains the original state.

The separate f64partial2850_unary body does call its retained-gradient helper before its Saved check. It is a different dispatch path and cannot be used to describe these ordinary opcode 57 cases.

The source-order result is conditional on the admitted normal reads and validators listed in report.json. It is not an observation of raw trial memory and is not a proof of every opcode 57 path.

## Small initial semantic domain

The first implementation should handle only a root's own Saved-version mismatch for ordinary single-command backward. It must not turn an arbitrary backward failure or an ancestor failure into a commit.

The request predicate should be exact and independent of the marker predicate:

- The application body is exactly 96 bytes, with HTORCH03 magic.
- Command count is exactly one, declared body length is 96, and frame flags are zero.
- The single 64-byte command record has opcode 57.
- The output and explicit seed handles occupy record words 1 and 2.
- retain_graph is record word 3 and is either zero or one.
- Record words 4 through 7 are zero. No trailing payload or batched command is admitted.
- Existing complete frame and state admission still applies. A versioned optimizer/inspection frame is not admitted by this predicate.

The two actual frozen frames have precisely this body, inside a 16-byte HTOWNR01 envelope. The frame streams, exact 112-byte requests and 48-byte responses are in this packet.

The selected node domain should initially require:

- A valid public own F64 result with normal successful lookup and structural validation; rank <= 4 and the existing finite count bound.
- Kind 5 (ReLU) or 11 (sqrt), requires_grad = 1, live Saved storage/version identities and D328 = 0.
- D664 = 0 and no view-root rebinding path. The current trace does not justify a general view or ancestor-graph error prefix.
- A live retained-gradient row with its retain flag equal to one.
- A valid explicit F64 seed with the same shape, admitted by the existing seed checks. Implicit seeding can be added later with its count-one rule, but is unnecessary to close the two current examples.
- The root's own D296 token, after complete structural Saved admission, returns exactly mismatch 5 from the read-only comparison in so_saved_check. A missing token, missing version, released Saved data, generic error 6 from elsewhere, or unknown validator failure does not select this path.

Eligibility checks must either leave state unchanged on the nonselected path or return the same ordinary failure justified by the original checks. A helper that mutates the error word and then falls through as if nothing happened is not acceptable. Preserve error priority on invalid handles, seeds, shape, and reserved request fields.

## Proposed execution order

Use a separate selected-failure path, not a reordering of every ordinary backward:

1. Admit the exact request and the root/seed domain above.
2. Detect the root mismatch with the structurally admitted so_saved_check result while the state error remains zero. Do not call graph_saved_check, set terror 6, and later clear it.
3. Capture the descriptor allocation floor before allocating any contribution.
4. Create the contribution with the existing f64ad_seed logic. This copies the original incoming seed and avoids aliasing an existing gradient binding or a caller-owned seed.
5. Call the existing f64binaryad_retain once for the selected output. It implements the existing contiguous retained-gradient policy and the existing-gradient accumulation path.
6. Complete finish_command(state, floor), require its success, require the sticky error still zero, and require the owner header validation used by the existing semantic commit.
7. Only then emit a distinct internal single-row marker for semantic error 6.
8. Skip the ordinary backward backend completely for this selected failure. No parent VJP, leaf accumulation, release_backward_saved, or second retained accumulation runs.

Do not move retention globally ahead of every f64ad_chain_check. Such a change would alter shape/seed errors, graph validity failures, ancestor errors, allocation failures, and normal accumulation order outside this small domain.

A practical implementation can place a request-aware wrapper around the selected ordinary command dispatch and use an explicit result distinction between not selected, ordinary failure, and completed semantic failure. The exact placement must preserve the existing whole-body entry/admission and request-context rules. A return value of zero with partially modified state must not be mistaken for safe nonselection.

## Resource and reference obligations

Reuse the normal allocation floor and cleanup path rather than manually dropping a contribution that may have become a gradient binding.

For the first retained gradient, f64binaryad_retain creates a policy-2 copy and f64ad_assign retains its gradient reference before binding it. For an existing nonleaf gradient, f64savedfix_accumulate_body creates the retained sum and replaces the binding through f64ad_assign. That function obtains the new reference before unbinding the old one.

Consequently, a temporary seed contribution, a temporary retained copy or sum, and an old replaced binding are different ownership cases:

| Object | Required outcome after successful prefix |
| --- | --- |
| Caller seed and its public handle | Original bytes, version, layout, handle and gradient state preserved |
| Incoming contribution copied by f64ad_seed | Collected if it is not the final retained binding |
| Final retained copy or sum | Kept alive by the output's gradient reference |
| Old retained gradient | Released only through the existing unbind accounting; public aliases must remain valid |
| Root output, parent graph and Saved tokens | Existing identities and references preserved; Saved is not released after the error |
| GC queue and temporary public value 2 | Finished through the original finish_command / graph_collect_since normal-return path |

finish_command clears temporary public value 2 only for new descriptors at or beyond the captured floor and then invokes graph_collect_since. The latter drains and checks the queue and can itself fail. The design does not treat it as an infallible cleanup or a global ownership theorem.

Any allocation, reference, version, cycle, queue or cleanup failure must leave the marker unset. The owner then follows its existing ordinary refusal or capacity-retry path and discards the entire trial. A trial that partially accumulated before a later failure is not committed.

Capacity retries start from the original owner state. Because no marker is written before the complete prefix and cleanup succeed, retrying an uncommitted trial cannot add the seed twice to persistent state. This needs an actual allocation/refusal control in the new candidate.

## Avoiding double accumulation

Normal successful backward stays on the old path and retains its contribution once. Selected root Saved mismatch takes only the new prefix and never enters the old backend. Each explicitly requested failing backward can legitimately add its seed once, as observed in PyTorch; a transport retry must not silently duplicate a committed request.

Test separately:

- First mismatch with no preexisting gradient.
- Mismatch with a gradient established by a previous successful retain_graph backward.
- Two explicitly issued mismatching backwards with different seeds.
- A seed aliasing an existing public gradient observation.
- retain_graph = 0 and retain_graph = 1.
- Output retain disabled, which must stay on the ordinary error path with no retained gradient.

No fixed fixture should be edited to hide a new behavior. The existing eight-case observer does not assume rollback in its two Saved cases; its captured output-gradient observations and Torch comparison can expose the intended change unchanged, apart from explicit new source/build/image identity binding.

## Marker, owner commit and Python response

The existing opcode 142 marker contract stays intact. Its magic number and request predicate must not be widened to recognize opcode 57 merely by changing one literal.

The candidate should use a distinct internal marker and an independent exact opcode 57 request predicate. A new owner-side discriminator can preserve the existing 142 check and additionally recognize the completed 57 prefix. It must bind request opcode, command count, canonical lengths, reserved fields, returned byte count, reply opcode, semantic error value, marker value and payload length. Ordinary errors and all other command contexts continue to be rejected atomically.

The proposed internal reply has 64 bytes:

- HTORSP03 / version 3 / count 1 / header status 0.
- A single row with opcode 57, semantic error 6, the new marker, and payload length zero.

The marker exists only between the entry call and owners::step_impl. It must never be returned directly to the Python client.

The existing owner semantic_commit block calls reply_error(co, ce) before dropping the old owner and returning the new one. reply_error writes HTORSP03 / version 3 / count 0 / status 6 and returns exactly 32 bytes. The outer owner framing therefore returns a 48-byte HTOWNS01 packet, whose 32-byte application body raises NativeError(6) in the unchanged Python parser. Remaining bytes in the internal output buffer are not transmitted.

This packet actually replays the complete frozen parser on both forms: the normalized 32-byte body raises NativeError with status 6; an unconverted 64-byte internal marker is rejected as ProtocolError. A fresh request-context test must check that only the intended completed prefix can select this normalization/commit route.

The NativeError class's general atomic-frame documentation should explicitly describe this named bounded semantic-error exception if it becomes a public contract. No general parser acceptance of arbitrary error rows is needed.

## Required candidate verification

Before implementation claims success on the merged basis, bind every changed and reused function to that complete source and perform the original source/build checks. Reconfirm the 31-unit dependencies, external calls, signatures, all resource limits and actual cold-build identity. This packet does not transfer ffb9 qualification to 7ebe.

Run the original frozen eight against the new image, then use a separate small matrix for:

1. The two original mismatch cases and their exact output-retained seed values.
2. Existing-gradient and repeated-failure accumulation without seed mutation.
3. Both retain_graph settings and retain-disabled controls.
4. Wrong seed shape/dtype, invalid/released output or seed, missing/released Saved and ancestor mismatch.
5. Canonical single request versus batch, trailing payload, nonzero reserved words and a different versioned frame.
6. Marker absence or mismatched request/reply context.
7. Allocation/cleanup refusal: original owner bytes retained and no partial prefix committed.
8. Original opcode 142 marker success/error behavior and ordinary successful 57 regression.
9. Returned application body is 32 bytes/count 0/status 6, the Python exception remains NativeError(6), and the session remains usable.

All new finite results remain separate from source33, original35, global ownership, default promotion and a full PyTorch rewrite claim.
