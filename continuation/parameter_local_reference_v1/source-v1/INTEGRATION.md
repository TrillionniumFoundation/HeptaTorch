# Parameter request-local handle return candidate

This candidate fixes the native success response for the existing atomic public Parameter frame: detach (opcode 19), then leaf flag (opcode 90) using wire.reference(1). The Python postcondition, metadata verification, Owner transaction, and numerical populations remain unchanged.

## Exact change

Only leaf_requires_grad is replaced. After its original public_node call has succeeded, the existing resolve_handle helper resolves the input handle. Both original half and legacy/F64 branches receive that canonical handle. Their complete bodies, flag errors, leaf validation, dtype validation, requires-gradient mutation, and view synchronization are unchanged.

The original unit54 already declares resolve_handle with the exact mutbuf,u64 -> u64 ABI. This adds one call and one instruction, no functions, no moves, no imports, and no public ABI changes. The original function has seven blocks and 16 instructions; the candidate has the same seven blocks and 17 instructions. Complete before/after and the single exact select-block edit are in component.json.

## Current basis and integration

The complete before body is from current R5 SOURCE 6eeb4d48418cc5d1043a6f42c3395ca855c606aa at the immutable source publication c52e2e1a55dc26df7d2c602d773eb749d81df249. The public method is taken from f2980849381e689fbf02c1855b81c02f79363a3b at 376237b820b06934d1a8a59d9527d748a85aefbe; the actual executed 0597247 method is byte-identical.

Apply the named full function replacement only when its full before body matches. R6 permute modifies another function in unit54. Do not replace a whole R6 unit with the R5 whole unit. The derived R5 whole-unit identity in the generation receipt is logical only, not a separately created object.

The complete component is 82fe9a9b7ca8ed533cf91e733671b96919ae8add; the standalone replacement body is 6ea2e78c9486cdaf7eef76652fb2b6deb998afae. All source/native/public identity cascades and actual image qualification remain pending. The existing unchanged atomic Parameter test must run on the new actual image. No existing qualification is transferred.

## What the evidence establishes

The actual terminal log shows that the native exchange succeeded and the strict Parameter response postcondition failed. It does not expose the complete response record bytes. The full source path shows that the raw local reference is passed through opcode 90, then returned unchanged by leaf_requires_grad and copied into the response value. public_node resolves the handle only for its internal validation.

The finite actual-text JS model executes the whole leaf/resolver/public-node/F64-gate and opcode90 dispatch functions with explicit model primitives. In that model, the original returns 4261412865 (0xFE000001) and the candidate returns the canonical public handle; the response payload stays empty. Twenty-one modeled cases cover direct/local handles, half/F64/legacy boundaries, flags, stale and malformed references, nonleaf refusal, view-sync refusal, and a preexisting error. These are NON_NATIVE observations, not real allocator, Owner, compiler, CPython, or Torch execution.

The source generator performs 127 checks, including all ten complete input identities, current SOURCE unit membership, complete function/unit inverses, original method equality, local SSA use and branch arity, actual external call signatures, and no repeated mutable-buffer arguments. This is a finite source check, not a full compiler validation.

## Replay

Construct U.identity(raw) as the complete Git blob / byte length / SHA256 triple. Read fixed-input.json, then call:

    new Function(generator_raw)()(U).run(input, readWhole)

readWhole must return the full exact raw text for each of the ten pinned inputs. Ordered roles are an array, so callback order is stable after JSON serialization. The whole returned value is saved in complete-generation-return.json.

For the bounded model, load the complete component and source proof. Use the replacement's complete_before/complete_after as before/after, and the proof.providers[name].complete bodies for every other function. Call the model program as documented in bounded-model-input.json. The whole result is saved separately; no original actual failure was rewritten.

Current branch refs and canonical production paths were not modified by this package.
