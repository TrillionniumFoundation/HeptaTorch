# Root collection capture: real Error boundary review and repair

This package independently reviewed Root's original v2 candidate and found a concrete NON_NATIVE failure: ordinary new Error and new TypeError values on this host have an intrinsic accessor-backed own stack property. The unchanged Tensor Capture b0b3add12c824e62cf2b49461d3f302278b0b3cd rejects all accessor fields, so the v2 candidate stopped before rendering. The complete counterexample, prior candidate and original six-edit derivation are preserved.

The original g22:35 execution remains UNKNOWN. Its actual primary return/throw was not recovered by these controls. No original Plan, Join, index, log, payload or decoder was called.

After that independent finding, the reviewer authored the narrowly scoped Root repair below. Its controls are author verification of the new repair; they are not a second independent review of that repair. Root must review and publish it before any distinct actual scope.

## Two candidate runtime sources

root-invoke-final.js exposes invokeFixed1071RootOnce28 with the original arguments plus CaptureFactory. root-error-capture-final.js exposes createFixed1071RootErrorAwareCapture(C, U, limits). Root supplies this exact pinned factory, the unchanged base capture codec and identity utilities.

The original Tensor capture file is unchanged. The Root factory has seven complete reversible edits from that file, including a Root-only function name, intrinsic-stack handling, and complete accessor-read observation. The invoker has eight complete reversible edits from Root's original v2 source: two descriptive strings and six exact local-latch changes. Root's earlier six-edit v1-to-v2 derivation remains separate and complete.

The entire metadata-read function is unchanged, including the 4,096-event bound, 16 MiB metadata bound, the c952 unknown-write identity denial, and exact tool return/throw recording. The Capture limits remain 4,096 events, 268,435,456 unique string bytes and a 4,096-character large-string threshold. No original window predicate, Plan or Join implementation is replaced.

## Exact intrinsic Error.stack exception

The Root factory obtains the own stack descriptor of a real new Error in the current invocation environment. It accepts an accessor only when all these conditions hold:

- The original value is an Error and the property key is exactly stack.
- Getter and setter are the same function objects as the observed intrinsic descriptor.
- Enumerable and configurable flags match that descriptor exactly.
- The returned value is a string or undefined.

All original Error own-field descriptors, complete cause data, and prototype names remain in the typed packet. Each intrinsic read records its exact path, descriptor sources and flags, attempted/returned/thrown flags, and complete returned value. A failed read also retains the exact original thrown value in the factory's local map, including null and undefined. rootIntrinsicAccessorReadOriginal(ordinal) retrieves that record and exact original throw.

Custom getter, custom setter or altered descriptor flags do not qualify for this exception. Date and arbitrary class objects still explicitly refuse a complete portable PASS. Existing descriptive name/message/stack reads remain unchanged; this package does not claim that every unsupported custom getter is never observed before refusal.

## Retain the invoker function object

Root must keep the exact evaluated invoker function object. Its getLastInvocationCapture() returns the local latch for the accepted invocation scope. After either a returned summary or an exception, Root must verify that the latch scope matches the scope it invoked.

Before any typed normalization, the latch retains complete_primary_return and complete_primary_throw with independent present flags and exact original value references. It also retains the original prepared return text, prepared snapshot, prepared original throw, every tool event, and the complete packet.

Before C.render, the complete portable snapshot is placed in the local latch and the external state. A renderer exception is retained independently as complete_renderer_throw and is rethrown. An external-state failure after local portable capture also leaves the exact primary and portable snapshot accessible through the retained function object.

For a failed intrinsic accessor, inspect local.capture_instance.rootIntrinsicAccessorReadOriginal for each original_Root_accessor_throw_ordinals entry. Unsupported values remain explicit failures; a local fallback is not a durable completion receipt.

The local latch is a volatile capture mechanism. Root must preserve the complete returned/throw state and snapshot before any subsequent persistence and must apply its existing unknown-write policy. A runtime reset before durable preservation remains UNKNOWN.

The exact old Root01 execution id is rejected. A repeated invocation using the same current namespace claim is refused before any fake or actual operation. This source package creates no actual GO or START and does not authorize an actual collection attempt.

## Finite controls

The complete program executes only explicit NON_NATIVE prepared-operation, tool and state substitutes. Thirty scenarios produced 2,104 SOURCE and control checks. They include:

- Real new Error and new TypeError instances, real cause chains, all own non-enumerable fields, complete stack text and descriptors.
- Exact null, undefined, false, zero, negative zero, string and bigint throws.
- Negative zero, NaN, infinities, finite floats, subnormal, bigint, 0/1/2/3-byte binary values, shared references, cycles and interned strings.
- Entire successful tool responses, original tool throws, and complete error returns as a distinct path.
- Same-scope refusal and exact old Root01 refusal.
- Renderer failures after an original return and an original throw.
- A state failure after the local portable snapshot is retained.
- Date/class refusal and custom intrinsic-stack getter/setter/flag mismatches.
- Injected intrinsic-reader Error/null/undefined throws, with exact primary and accessor throws retained.
- A progress callback exception after 200 explicitly fake tool responses.

The intrinsic-throw controls evaluate the unchanged new Root factory source with a local Reflect parameter substitute. They do not modify global Reflect, global Error, or any original metadata implementation. All other controls use the normal current runtime intrinsics.

There are 28 fake prepared-operation calls and 205 fake tool calls. Actual Plan/Join, index/payload/log reads, decoding, GO/START and refs are all zero. Immutable SOURCE artifact storage is outside those tested operation counters.

## Complete results and fresh replay

The first complete result is 1,235,764 bytes and is preserved in two bounded exact-text parts. Its logical aggregate was not created as one Git blob.

The fresh replay reads 22 complete immutable SOURCE/evidence objects, 1,725,345 bytes. All complete deterministic assertions, source identities and case semantics match exactly. The fresh complete result is 1,257,790 bytes; the complete replay return containing it is 1,402,553 bytes and is preserved in three bounded parts.

The first and fresh full results are intentionally not declared byte-identical: real Error stacks include different caller frames. Every original stack is retained without normalization in its respective full result. Only the explicitly identified deterministic assertion projection excludes those variable live stack strings.

Replay entry:

replayFixed1071CaptureV2SOURCE(fixedInput, readWhole)

The callback returns the entire immutable UTF8 SOURCE/evidence text for each supplied pin. The program verifies full UTF8/SHA256/Git identities, original six edits, the new seven/eight edits and all inverse transformations. It also reconstructs the complete first result from its saved parts before running the new controls.

Root may then independently review the two candidate runtime sources and their full derivations. No native, mathematical, collection or application qualification follows from these SOURCE controls.
