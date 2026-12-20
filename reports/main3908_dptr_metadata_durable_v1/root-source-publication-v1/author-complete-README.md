# Dptr metadata durable IO — SOURCE delivery

This package adds immutable Git storage and a Root runner to the unchanged Dptr metadata host published at `4a909ad458cfe429b901421fb3334befc47bc3d9`. It does not start that host. There is no actual START, GO, original-log read, metadata decode, native execution, Torch execution, archive access, workflow dispatch, or ref update in this delivery.

## Fixed interface and scope

The adapter exposes `readBlobRaw(pin)`, synchronous `capture(record)`, `publishOriginal(path, Uint8Array, details)`, `readPublished(receipt)`, and `snapshot()`. Additional methods support exact admission, captured-value persistence, and release of verified duplicate bodies.

The complete source manifest is `tools/host_receivers/main3908_dptr_metadata_durable_v1/source-manifest.json`, blob `f223a087df9a2393b53edf64aee7a2ec829fb9ef` (5797 bytes, SHA-256 `d71bdf7cde477822ec8d9982ecb19130d7a5bdc43b83c3b74aec81e336ab9ce1`). It binds the original host loader, all adapter programs, the configuration, and the 35-row source-read roster. Those 35 original source files total 688,371 bytes. They exclude the frozen original job log.

The original host and its 35 source inputs are unchanged. The adapter reuses the complete 7,655-byte proven Git IO implementation `fcf6895c3a26fbf6e7ccaeebc5a8b8530ae9b5af` without edits. No RootFreeze behavior is used by the actual runner.

The fixed metadata attempt is run 50577550262, job 156063223818, workflow 460998830, attempt 1, head `94e298b5d6efc00c36fc47bdf9d2c2642de398ee`. Its frozen log is 584,822 bytes with SHA-256 `e93f609d3657adb5b40d6c69c520fff178422febe8ea0b876f4bf0ca787fc58c`, Git blob `6c9febadc4d667c3be2fa36a3c4551e79854460e`. SOURCE preparation explicitly rejects reads of that blob.

## Storage and exact reconstruction

Publication follows the original host order: one complete inventory, 25 complete raw parts, and 22 whole-file receipts. A raw part has at most 675,000 bytes and is stored as canonical raw base64 in an immutable Git text object. The encoded object has at most 1 MiB; the largest raw part needs 900,000 encoded bytes. Each encoded object and index receives a full remote readback.

A whole-file index reuses every earlier saved part. The host's saved-part receipt is a wrapper: `details.complete_saved_parts[i].receipt.complete_publication` is the adapter receipt. The wrapper's path, identity, completed-readback flag, exact adapter receipt, original part identity, and contiguous offsets are all checked. No duplicate large whole-file blob is created. The maximum original file is 2,687,657 bytes in four parts. Both zero-byte stderr/stdout originals retain their own file indices and complete zero-byte identity.

`readPublished` uses actual Git reads, including for a body previously read by the same adapter. It checks the complete index, canonical base64, each part's bytes/SHA, offsets, final EOF, and the whole-file identity. Input-source caching is never substituted for an output readback. The live method accepts only receipts completed by the same adapter instance; durable indices include every immutable part needed for a later independent readback without decoding the original log again.

Every host callback is captured synchronously before external storage. Uint8Array fields become complete base64 entries with explicit object paths and identities. BigInt, undefined, and negative zero have explicit reversible tags. Unsafe Number values are rejected; original unsafe integer and decimal lexemes remain exact strings or the original lossless markers. Original binary JSON is not reparsed by the storage layer.

The fixed host binary capture population is bounded at 12,657,534 raw bytes; one complete serialized record is bounded at 16 MiB, with at most 256 callbacks. Records are persisted as contiguous ASCII pieces of at most 675,000 bytes. After all pieces and the capture index are fully read back, duplicate resident record bodies are replaced by complete immutable backpointers. Before that point, the local raw record is retained. The final outer return is synchronously captured for Root before caller-side freezing.

## Failures and unknown outcomes

The local fallback retains each complete pending value before calling external state storage. First I/O failure evidence, the complete failed tool response or original thrown exception, and any later state/capture exception are separate fields. A secondary exception cannot remove the first evidence.

An unknown create is never repeated. The unchanged base IO performs one read-only probe of the exact expected Git SHA and then stops, including when the object is found. The wrapper also stops on capture/state failures. The complete pending bytes, IO history, failed responses, and capture envelopes or their verified backpointers remain available. There is no automatic decoder retry or cross-runtime resume. Runtime-local guards are not represented as a global atomic lock; Root must preserve the durable attempt and authorization history.

All Git operations in the runner have a 45-second bound. A timed-out create remains an unknown mutation. A later read-only investigation of its expected SHA is distinct from permission to resume the decoder.

## Root-only execution interface

Read and verify `load-root.js` and the manifest in full. Instantiate the loader with the real immutable Git tools and a synchronous session state interface:

```javascript
const prepare = new Function(loadRootRaw + "\nreturn prepareDptrMetadataDurableRoot;")();
const runner = await prepare(manifestPin, tools, {
  get: key => load(key),
  set: (key, value) => store(key, value)
});
```

`runner.sourceOnly()` reads all 35 original source files and returns HOLD. It does not instantiate the original metadata host, read the log, create START/GO, or call a decoder.

`runner.expectedControls()` returns prospective host-START and Root-GO values. These are templates, not published authorization. Root must approve and immutably freeze both exact values, perform full remote readbacks, then call `runner.expectedControls({host_start, root_authorization})` to obtain the separate runner-START value. Root must freeze and fully read back that third value as well. All three pins contain the complete byte count, SHA-256, Git SHA, and any path supplied in the bound templates.

Only after those steps and a separate explicit Root GO may Root invoke once:

```javascript
const result = await runner.execute({
  mode: "decode-and-persist",
  actual_executor: "root",
  host_start,
  root_authorization,
  runner_start
});
```

The runner verifies all source inputs and all three complete control values before instantiating the unchanged actual host. The original log can then be read exactly once by that host. The runner captures the full host return before persisting terminal captures. On failure, the returned object includes complete local fallback values and all full capture records or verified storage references.

Root must capture the returned value before additional output/IO and freeze its complete reversible envelope using the pinned capture codec; do not round-trip physical integers through ordinary JSON Number. `capture-codec.js` provides `pack`, `render`, and `parse` for that purpose. Never invoke `execute` again after a return, exception, runtime loss, or unknown write. This package supplies no automatic continuation mode.

## SOURCE validation and immutable history

The author SOURCE review passed 335 checks and 132 explicit non-native fake-I/O controls. Controls cover canonical binary lengths 0/1/2/3, both empty originals, saved-part whole files, the fixed four-part maximum, wrong SHA/offset, an old runtime guard, a pre-START log request, unknown create found/not-found, synchronous capture failure, combined primary I/O and secondary capture failures, and complete record release only after verified persistence.

The fresh SOURCE loader read 53 unique whole Git blobs, 1,548,618 bytes. Its complete deterministic 206,065-byte result exactly matches SHA-256 `b8e50ea3e0639b3d11fe0ab7a3cee4d9b5c2c7e76e0fe800a5ce2c26cb3ca922`. Full original and fresh simulated failure diagnostics, including engine stacks, are saved separately. Only volatile engine-stack strings are separated from byte-equal deterministic comparison; error messages, full tool responses, pending values, and all diagnostic data remain available.

The complete source revisions retain the original adapter/runner drafts and every forward/reverse edit. No existing metadata predicate, archive limit, native predicate, numerical threshold, or original inline failure has been changed. SOURCE validation grants no actual metadata, native, image, or numerical qualification.

## Tool-exception boundary follow-up

The initial source snapshot remains preserved as Ready 7c2a867a56cfe4aee65d0a00da0b561b35748820. An independent non-native GET control showed that the unchanged base IO could replace a thrown null with a TypeError while formatting it. The complete counterexample is retained, including the first snapshot and fake request.

The adapter now retains the original thrown value and complete Git request locally before attempting external state capture. Null and undefined use distinct reversible descriptors. An Error retains its complete observed stack and own data properties; the host's native Error.stack accessor is recorded explicitly. The unchanged base receives a separately identified DptrRecordedToolThrow wrapper, never an assertion that the wrapper was the original exception. Any secondary state-capture exception is retained separately. The raw original value also remains available through originalToolThrows() if a nonstandard thrown object cannot be encoded.

The new check-tool-throws.js runs only explicit in-memory fakes: GET null/undefined, CREATE null/undefined with the expected object found or absent, and secondary capture failures. Each unknown create still permits exactly one read-only lookup of the expected Git identity, then stops. These controls do not instantiate the metadata decoder or read the actual log.

The complete original 132 binary-storage checks remain available in check-io.js. Its one Error-evidence assertion now follows the original exception descriptor through the distinct wrapper; no storage, numeric, lifecycle, or metadata predicate is removed. Historical source results remain immutable. The new Ready states the precise follow-up checks and retained failure history.

Root must review the new complete source manifest and generate source-bound controls for it. No existing actual START, authorization, or result is supplied by this source package.
