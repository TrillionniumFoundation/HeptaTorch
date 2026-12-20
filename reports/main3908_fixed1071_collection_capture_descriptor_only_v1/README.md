# Root collection capture: descriptor-only correction

This is a Root-only SOURCE correction following the reproduced custom Error.stack pre-read defect. It does not execute a collection, Plan, Join, saved index, original log, payload, ZIP/member decoder, GO/START, native program, or ref write.

## Preserved history

Prior Ready ebb90c90be19d71f87089d1a932d6680cf8a4e23 remains byte-for-byte historical. Its capture 4bae69720228c47ef8c4846cff5c9df4a034205e and invoker 9bb8d6c9dac5827cebc1ec9f1f598e1b32e4c639 are not accepted as the final correction. The new complete controls reproduce a real custom Error.stack getter count of 2 in the prior capture even though capture_failed is true. The original target Error remains locally available. The prior complete source package, first/fresh observations and all earlier failures are retained in the publication roster, with their original paths and body pins.

Original actual g22:35 / fixed1071-preserved-collection-root-01 remains UNKNOWN. No prior original window, failed CREATE, metadata read or Join outcome is reclassified.

Authorship: this author independently examined Root's earlier v2 and then authored the Error support correction. Root found the additional pre-read defect. This package is the author's corrective implementation and focused tests, not an independent qualification of this new implementation.

## Exact current runtime sources

- Root capture: e701f520a583df6e67576fbc654cf6b31b95c6da, 14049 bytes, SHA256 8749f5e8afeacb54cdcc7866c8b5da223133a1a8fd0d4b3d5b1855b2d920c00d.
- Root invoker: ce23352fdf915102aa50d260b44775e33e1a18c3, 9353 bytes, SHA256 2924a3350010bea64eb99098e87bb2407a95af713f6a87306191b53c838bde75.
- Complete capture before/after and 7 exact coordinate edits: e46c573dfbbd8149b320991f3a1bdf196ac92b90.
- Complete invoker before/after and 3 exact coordinate edits: 1c01165bd15d1e031693955d31a79430a5e73d4c.
- The original Tensor capture b0b3add12c824e62cf2b49461d3f302278b0b3cd and base codec 96dda126a1569da8495961823a110ebd08252154 are unchanged.

The capture's 10 existing methods and the entire invoker metadata reader are compared as complete function bodies against the prior version. The change is confined to descriptor inspection, the guarded intrinsic stack-read path, safe error metadata, and the local accessor/capture-error retrieval interfaces.

## Descriptor rule and read order

Error summaries inspect descriptors. They do not evaluate e.name, e.message, e.stack, or thrown[key]. Prototype constructor/name metadata is accepted only from data descriptors. Getter/setter source uses Function.prototype.toString.call(fn), bypassing any own fn.toString property.

Before reading a native stack, all own Error properties are checked. An accessor is refused unless it is the exact observed intrinsic stack getter/setter with the same enumerable/configurable flags. Inherited name/message accessors and object/function formatting values are also refused before the native getter, because native stack formatting could otherwise invoke custom conversion code. A custom global Error.prepareStackTrace formatter is refused.

The one allowed intrinsic read occurs only through rootReadIntrinsicStack. It creates a complete attempt record before Reflect.apply, then stores the exact return or the presence/type/local identity of the exact original thrown value. Error metadata receives its stack string and read ordinal from that record; it does not make a second read. Shared Error references in one complete packet are represented as aliases and do not cause another stack read.

A failed unsupported capture preserves the original packet in the local fallback. A failed intrinsic read also preserves its exact original throw through rootIntrinsicAccessorReadOriginal(index). captureErrorOriginal(index) exposes the exact local internal capture exception without forcing its stack accessor. These local interfaces must be read in the same live runtime if encoding or rendering fails. They do not reconstruct state lost in a runtime replacement.

The original primary return/throw references are latched before descriptor summarization and encoding. The original complete return raw is separately retained. The full portable snapshot is retained locally before the external state callback and before rendering. A secondary renderer/state exception cannot overwrite these local references.

## Focused controls

The fixed program d20f417410c7a16a266d1617b20fbbec26a0fbf3 and input cbfa2c1a6af4ba3d98c5fa641d1b2053527ecb58 completed 343 checks and 37 explicit NON_NATIVE case rows. They make 33 tiny fake operation calls and 4 fake tool calls. Every actual Plan/Join/index/log/payload/codec/GO/START/native/Torch/ref count is zero.

Controls cover:

- The preserved prior custom-stack counterexample, and zero custom stack getter reads on both original return and throw.
- Own name/message/cause accessors, inherited name/message accessors, prototype.constructor accessors, getter-function toString accessors, message-object coercion and the primary status accessor.
- Real Error and TypeError objects, causes and non-enumerable data, with an audit of exactly one native stack read per distinct Error.
- null, undefined, false, zero, negative zero, string and bigint original throws; binary64 special values, binary bytes, bigint, shared references and a cycle.
- Complete fake tool error returns and real Error/null/undefined tool throws, with alias preservation.
- Renderer and external-state failures after the primary and portable snapshot are retained.
- Explicit locally injected Error/null/undefined failures at the sole intrinsic-read call boundary, preserving the exact attempt and original throw.
- Date refusal, old Root01 refusal and same-scope second-call refusal.

The Reflect audit/injection is a lexical argument to the evaluated Root capture factory; it never mutates the global Reflect or Error objects. All constructed Errors are real Error/TypeError instances.

## Complete results and fresh replay

First complete result: 76106c7d7120e83b6219ec8ed1853b1af79bf5a5, 405066 bytes, SHA256 6150885bd3ce1e5c918fbb26b6e07666fa6439cf6ed58d2a9e68f92aa8903270.

Complete fresh output: 26f3c35656e06136fd4cbb632a7add4ea56f395d, 433300 bytes, SHA256 38631a98dd71479245e4ac9a0ee28ac3dfa333cbca878a6b45c28993a36f25f0.

The fresh replay independently whole-read 19 Git blobs: 17 replay dependencies plus the replay program and fixed input. The 17 dependencies total 633119 bytes. The complete 53935-byte deterministic assertion projection is byte-identical. Both full outputs preserve their original real Error stacks. Their whole bytes differ because the real engine stack records the fresh call path; no stack normalization, fabricated Error or blanket whole-output equality claim is used.

Replay entry: replayFixed1071DescriptorOnlySOURCE(fixed, readWhole).
Program: 8a1f21d0c6c63b623783142bda513a5067c9f99c.
Fixed input: 28bd08cbff3ec983dba7ad0c2df2803b89ead54d.

readWhole must return the complete UTF8 body for a declared immutable SOURCE/evidence pin. The replayer verifies full Git blob identity, byte count and SHA256, verifies both complete source inverses, runs only the small NON_NATIVE controls and compares the entire deterministic projection. The returned complete fresh output must be preserved as observed.

## Root invocation constraints after separate approval

This package performs no actual invocation and grants none. If Root later reviews and publishes the sources and authorizes a new independent read-only collection scope, evaluate and retain the exact invoker function object once. After either its return or throw, inspect fn.getLastInvocationCapture() in the same cell before any further normalization or persistence. Keep the original primary status and raw text separately.

Use the complete_portable_snapshot_before_rendering for portable persistence. The local object includes capture_instance methods and exact original values; do not pass that whole local object to the plain base codec. For an unsupported value, retrieve the original packet/error through the explicitly retained local interfaces and preserve the failure rather than declaring complete portable capture.

The event limit remains 4096, unique-string vault limit 268435456 bytes, string threshold 4096 and metadata blob cap 16777216 bytes. No collection validation, source identity, previous failed/unknown scope, numeric predicate or native eligibility changes.
