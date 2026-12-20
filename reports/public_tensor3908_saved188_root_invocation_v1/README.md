# Tensor3908 saved188: Root invocation capture

This SOURCE package supplies a single invocation wrapper for the unchanged, published saved188 host at commit `3157985e034f4b3842c96e74ae6d5982974bd2e3`. It does not create actual authorization, read saved ZIP parts, invoke the original loader, or run a decoder during review.

## Exact call

Evaluate complete `invoke.js`, then create one object:
```js
const call = createTensor3908Saved188RootInvocation(
  fixedSourceInput,
  pin => completeSourceCache[pin.blob_sha],
  { tools: rootGitTools, load: rootLoad, store: rootStore,
    capture_source: optionalSynchronousSourceCapture }
);
```

The cache must contain all 35 original loader/source roles and the unchanged complete capture codec listed in `fixed-source-input.json`. Cache reads are synchronous. The constructor validates every whole UTF-8 length, SHA256, Git identity, and the exact literal source map of corrected loader c83ff950. It only evaluates its function definition. It never calls the original pending preparation or actual loader during construction.

Root supplies its separately published GO and START, their complete original texts, and its GO publication commit. No placeholder GO or START is constructed by this package.

```js
let originalReturned, originalThrown, didThrow = false;
try {
  originalReturned = await call.invoke({
    source_publication: "3157985e034f4b3842c96e74ae6d5982974bd2e3",
    request: {
      mode: "receive-fixed188-original-members-once",
      execution_id: rootExecutionId,
      root_go: publishedGoPin,
      start: publishedStartPin,
      root_go_publication: actualGoPublicationCommit
    },
    complete_root_go_raw: fullGoText,
    complete_start_raw: fullStartText
  });
} catch (value) {
  didThrow = true;
  originalThrown = value; // includes exact undefined or null
} finally {
  // This is local synchronous capture. Persist only after obtaining it.
  const captured = call.snapshot();
  // Preserve captured, didThrow, and the exact return/throw in the Root session.
  // Existing bounded Git publication is a separate Root operation.
}
```

Keep this same `call` object and `call.retained_loader` during the whole invocation. The corrected loader installs `get_last_execution_capture()` on that function object. The wrapper calls it in its own finally block before returning or rethrowing. It does not reevaluate the loader to get a new function, reset the original fixed-ZIP guard, or offer retry/resume.

## Authorization and IO order

The original GO has 13 exact fields and START has 10; their full values come from the unchanged original receiver. The wrapper checks exact key sets and values, all 35 host source pins, fixed profile, full Plan, saved-publication provenance, execution ID, GO publication, single-call mode, and the original false qualification/execution flags. Its added SOURCE publication binding lives in the invocation bundle, not as an extra field in the original GO schema.

Original IO still performs actual full Git reads of GO followed by START. Both complete responses are captured before shape or identity inspection. CREATE is refused until these two readbacks match the independently supplied complete texts and original pins. Source-cache reads cannot substitute actual ZIP-part reads. The exposed tool surface contains only immutable Git blob GET/CREATE, with the same repository. No job-log API, ZIP endpoint, refs, or dispatch exists.

## Complete local capture and persistence

Every actual tool argument/response/throw and state call argument/return/throw is synchronously captured before delivery to its consumer. State/source callbacks receive detached copies. An independent thrown-presence flag distinguishes a thrown undefined/null from a normal return. A secondary state or snapshot error is retained alongside earlier tool failures. The wrapper preserves the original loader return/throw; inherited original IO behavior itself is unchanged.

Capture records preserve all ordinary values through the existing complete capture codec. Uint8Array bytes have complete base64 identities and paths; bigint and undefined have typed paths. Already-existing JavaScript Number values, including negative zero and fractions, have explicit binary64-bit paths. Raw JSON strings and all integer lexemes inside them are unchanged. Complete Error own data and descriptors, actual name/message/stack, and graph-reference paths are recorded. The initial candidate wrongly rejected V8's standard Error.stack accessor; the preserved NON_NATIVE failure and three full reversible edits are in history.

`call.snapshot()` gives complete captured events, explicit original return/throw values, and receiver-snapshot status. For a JSON-safe representation of a value, use `call.portable(value)`. On an unsupported capture shape, the complete raw value was retained before conversion; its ordinal is listed and available through `call.original_capture_fallback(ordinal)`. Do not interpret a FAILED or NOT_INSTALLED receiver snapshot as a complete receiver result.

The wrapper retains complete evidence in memory until Root persists it; it does not publish capture evidence recursively during original IO. Equal string bodies are interned to reduce duplicate memory. Root should persist complete event records in bounded pieces and retain exact whole identities, rather than create an enormous single aggregate blob. No measured actual memory or actual receiver success is claimed.

## SOURCE review and scope

`reviewTensor3908Saved188RootInvocation(input, readRaw)` uses complete pinned SOURCE texts plus explicit small NON_NATIVE loaders and IO. It checks full authorization-object compatibility against the original receiver, zero actual constructor effects, complete return/throw capture, binary and exact-number representations, state-copy isolation, primary/secondary failures, snapshot failure, and a second-call refusal.

`replayTensor3908Saved188RootInvocation(packet, readRaw)` independently reloads the complete SOURCE, reproduces the full review result byte-for-byte, and checks all three initial-error edits in both directions. It never reads the eight saved ZIP bodies or executes the original loader/codec. The original 188 members / 51,917,423 bytes / 242 stored parts and all original ZIP/IO/budget/numerical boundaries remain unchanged.

Only Root may subsequently authorize and invoke the actual saved188 member reception once. This package adds no numerical, Tensor, native, or Torch qualification.
