# Control plain-result persistence

This component saves the plain object returned by the fixed aad345 Control reader. It has no reader, capture, log, artifact, qualification-worker or Git ref API. Root supplies the result of its one authorized reader invocation and remains responsible for the external once-only guard.

## API

```js
const create = Function(programRaw + ';return createNLLControlPlainResultSaver')();
const saver = create(H);
const preserved = await saver.save(plainResult, IO, outputPrefix, onSeal);
```

`H.identity` must accept an exact UTF8 string or a Uint8Array and return all three identities. `IO.put(path, raw)` must create the immutable blob, read the whole blob back, verify its identities, and return its complete path and three identities. `outputPrefix` is a new explicit relative directory ending in `/`. `onSeal` is mandatory and awaited immediately after each verified physical write. Root should use it to notify or durably record each pin; if its IO caches written bodies, root may release those cache entries after verified writeback. This component does not maintain a cross-call cache.

Do not call the reader again to use this saver. The Control reader has no `getWhole`, `getJSON` or `getCompleteColdReport` method. This API accepts the already returned plain object, including the fixed entry's registration/provenance fields when present.

## Stored bytes

Every original body must correspond exactly to a verified entry in the ordered twelve-role availability table. Unverified, missing and partial roles receive no invented body. UTF8 bodies are saved verbatim, including the empty string. Binary bodies retain their original canonical base64 text; the decoded bytes are independently checked against the original binary three-identity record. The base64 carrier has a separate UTF8 identity. Recorded modes, mode provenance, raw/gzip encoding and encoded identities remain in the body metadata.

Each carrier is split on complete Unicode codepoints into physical parts of at most 400000 bytes. Empty UTF8 creates one zero-byte part. A physical manifest records ordinal, byte offset and complete part pin, plus both whole identities. Logical whole paths are not written or fetched. A one-part carrier can naturally share its Git identity with its original bytes; the manifest makes no claim that such a blob is absent.

The entire plain result, including every original raw_bodies field and all additional plain metadata, is also saved as separately identified derived JSON. Original report and control bytes are not replaced by that JSON. Existing exact-decimal marker objects are retained, actual BigInt values use an explicit __exact_decimal_integer__ marker, and negative zero is serialized as -0. Unsupported cyclic or non-plain values, accessors, symbols, undefined values and sparse arrays are rejected instead of silently omitted.

`OUTPUT-INDEX.json` points to all originals and the full derived result. If the index itself exceeds one physical part, its complete text is saved in parts and the returned `index` is the real index-manifest pin. The returned value also includes `index_parts`, `derived_result`, all written `pins`, the original reader status and `qualification_promoted:false`.

## Boundaries and failures

The original Control single-file limit remains 2097152 bytes and its source-only console limit remains 8388608 bytes. The 400000-byte limit is a new storage-part bound. These limits do not change the cold reader's separate 2 MiB transport contract, any SOURCE budget, or any native qualification gate. No RSS/heap bound or actual runtime fit is claimed.

The saver preserves INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK as incomplete. It does not execute or interpret the four controls, transfer the old 252 qualification, reconstruct omitted members, or upgrade availability/native/PyTorch status. A callback or storage failure stops further writes and leaves already reported immutable pins available for recovery. All writes before a completed index are partial persistence, not a completed source qualification.

## Verification and invocation state

24 direct source/contract checks and one finite pure-JS boundary-check run with 44 assertions passed. The finite run used only synthetic incomplete-shaped metadata and in-memory IO; it made three synthetic save calls, including an intentional callback failure. It did not call the Control reader, an old entry, Python, SOURCE/native code, Git, logs, artifacts or Actions. It was not a source-only success fixture.

The saver has had zero actual-result applications. No review entry or actual input file is created by this package. The independent peer can review `review-input.json`, the full source, `CONTRACT.json` and the sealed finite findings directly.
