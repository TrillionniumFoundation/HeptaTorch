# Fixed1071 independent durable metadata batches

This is SOURCE only. It does not authorize another collection run. The existing Root01 UNKNOWN, Root02 FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED, and all original window failures remain unchanged. Root02's 16,006,016-byte local capture and its original error response were not remotely persisted; this package does not reconstruct them.

## Static request location

The complete original CollectionJoin loops over whole-file ordinals in ascending order. The original Root callback rejects an isError return before yielding raw text, and the convergence wrapper increments fileChecks only after a successful metadata get. The retained Root02 summary therefore locates the stopped next request at ordinal 65, the 66th file:

- Original path: applications/step16x2/a/f32step16/observed/native/09/requests.frames.bin.
- Metadata receipt: 0d044999e7f51c22956458eb6a19ec57311d45eb, 2,381 bytes, SHA256 70b284fdbbc153374febcb266dba46762845496e1c5834cbbe89306a6d4afec0.
- Original binary file: 107,576 bytes, SHA256 7e99c021a7fbe2b0b77117509f5e1e18f6b6c19e6606de11fbaeebcde7044820.

This identifies the request from complete source and the saved W0 terminal. Neither that receipt nor its binary payload was fetched. The reason for the isError remains UNKNOWN_FROM_RETAINED_FULL_EVIDENCE.

## New source interface

Use prepareFixed1071DurableBatchSource(input, readWholeSource). The supplied input has batch_source_publication=null, and actual GO, START, payloads and logs are null. Preparation binds all 15 complete sources and creates the original prepared object without invoking Plan.admit, CollectionJoin.join or Window.

The returned runActual(scope, blobTools, state, onCheckpoint) is a future Root-only entry. It requires an actual new SOURCE publication and separately published, whole-read-back GO and START objects with the exact new schemas returned by requirements(). No such objects are created by this package. The original prepared.runActual is called once with its unchanged original authorization. Both the local factory guard and a separate issued scope guard reject another invocation. A runtime replacement requires a new explicit Root decision; this code never resets or recovers an old guard.

The state adapter is synchronous: get(key) returns the retained value, and set(key, value) returns undefined. For a Map, use `{ get: key => live.get(key), set: (key, value) => { live.set(key, value); } }`. The checkpoint callback returns `{ status: 'ACK_COMPLETE_DURABLE_BATCH', complete_manifest: receipt.complete_manifest }` only after exposing or retaining the already whole-read-back manifest pin. A direct Map.set return value is intentionally rejected before any metadata tool call.

## Durable sequence

Each batch has at most eight original metadata requests. A 2 MiB declared-byte target triggers an earlier flush; a single larger metadata object remains admissible up to the unchanged original 16 MiB bound. Each complete original tool return or throw is captured by the unchanged Error-aware capture and unchanged lossless envelope codec. JSON integer lexemes and binary strings remain in their original raw metadata text.

The complete batch capture is split into at most 600,000-byte ASCII pieces. Every piece is created once and read back in full; a full manifest then binds the ordered pieces, complete capture identity, event range and preceding manifest. The checkpoint callback must acknowledge that exact durable manifest before the wrapper releases the batch or requests the next one. The callback must retain or expose its manifest pin so Root can locate it after a host replacement.

Any uncertain CREATE, invalid CREATE response, thrown or invalid whole readback, or failed checkpoint acknowledgement stops the sequence. No automatic retry or read-only recovery is performed by the wrapper. The original primary exception, including null or undefined, remains distinct from persistence errors. Pending full capture text, the exact uncertain write identity and complete failure response remain available through snapshot().

Original metadata tool envelopes are stored completely. Successful journal-write readback bodies are verified against their exact immutable content pins; their complete tool envelopes are not claimed as retained. Unknown journal writes cannot produce a truthful durable completion marker. Previous confirmed manifests remain valid, while any current unfinished capture remains local and explicitly incomplete.

After the original operation ends, the last metadata batch is persisted before the complete original return/throw, unchanged wrapper snapshot and return raw are captured in a separate final outcome. A failed original collection may have a complete durable failure capture; this does not turn it into a successful collection.

## Evidence and limits

The original Plan, CollectionJoin, Window, convergence wrapper, provenance validator, prepare function, Error-aware capture and envelope codec are byte-identical dependencies. The old Root invoker is preserved as a full beforeimage; the new factory is in a separate namespace. Its complete source replacement ledger is reversible without editing the old published path.

The package includes a 35-check static request deduction, 58 SOURCE interface checks, one exact 15-source pending preparation and 14 NON_NATIVE control scenarios with 396 assertions. Mock tools do not invoke the original Plan, Join or Window, read original payloads or logs, create actual STARTs, execute native/Torch, or write refs. The original synthetic mixed-case execution-label rejection and its complete one-edit correction are retained. Stack-bearing mock observations are preserved whole; only the explicitly deterministic assertion result is compared across fresh runs.

Original 4 MiB/16 MiB/64 MiB global refusal results, all numeric/native qualification requirements, and whole-project HOLD remain unchanged.
