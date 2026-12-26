# Unbound hosted reference-artifact readback and original preservation

## State

This package is a SOURCE-only candidate for the frozen 69b0 reference artifact consumer. The input is `UNBOUND_NO_CONSUMER_TARGET`. There is no actual consumer target, registration, capture, bound entry or workflow activation in this package. No candidate factory, reader, saver, decoder or actual entry has been called.

The original reference-only job and the artifact twelve-fixture job are separate tasks. Neither may be used as this consumer's actual target. The newly observed successful reference-only job and its exact RETENTION log payload do not establish that this hosted reader has obtained a ZIP or a physical retention archive.

The source code is `read_and_save.js`; the only exported method is:

```javascript
createNLLReferenceArtifactHostedReadback(H)
  .readAndSave(IO, inputPin, capturePin, onSeal)
```

This documents a future interface, not permission to invoke it now. The supplied unbound template rejects before reading a capture or creating output.

## What it preserves

The program reads an already saved, exact dd7 capture and its original intent. It accepts either a complete whole UTF8 body or the existing complete UTF8 parts/manifest representation. It checks the full tool-response content against the complete terminal. The actual run and job must be completed with the fixed real target identity; their conclusions and failure steps remain unchanged.

After these source and capture checks it saves the raw capture, intent, registration, actual consumer input, original reference registration, its three complete pinned registration metadata objects, exact separately pinned RETENTION log payload, complete tool response and merged terminal. It does not invent separate consumer stdout, stderr, PID, EOF or runner receipts.

The reader then handles the original OWNED_LEAF packets. Every observed packet block has a saved normalized representation and an exact timestamped log span. Normalized packet text is explicitly log-derived, not falsely described as a separately obtained original file. Each complete decoded group is saved before later MANIFEST or RECEIPT checks. If the terminal ends in an incomplete group, all already verified groups and the whole failure output remain available.

A complete valid manifest reconstructs the four fresh original reference API bodies, outer INDEX and RETENTION, and every selected original runtime or installation-report body. Each logical mapping references real saved physical pins. The original bytes and their three identities remain separate from any base64 text-carrier identity. An empty UTF8 body is an actual empty body, not a substitute for a missing body.

No original JSON is parsed and then reserialized as its replacement. Raw RETENTION, INDEX, MANIFEST, RECEIPT, FAILURE, runtime reports and all other returned files remain exact. Unsafe decimal integer lexemes and negative zero therefore survive. Derived metadata uses explicit BigInt/negative-zero markers; only the declared exact root-relative negative-zero paths may be restored, so original marker-shaped objects remain objects.

## Packet and body limits

The original consumer limits remain unchanged. The whole packet set is limited to 2 MiB, with original 24,576-byte wire chunks. Before allocating or expanding a complete group, the new outer guard checks its declared original size against its own role:

| Group | Maximum original bytes |
| --- | ---: |
| Physical transport part | 400,000 |
| MANIFEST | 2,097,152 |
| RECEIPT or FAILURE | 65,536 |

The original pure 530240 and 004596 libraries are unchanged. The new guards additionally enforce exact header/PART fields, canonical base64 including pad bits, exact partition size/order, fixed gzip level 9 and positive zero mtime, three identities and role ordering. Only one complete group is given to the decoder at a time.

There may be at most 600 logical bodies. This is not the physical-part bound. The original total return limit is 128 MiB, including API4, INDEX, RETENTION and every selected body. A single original body is limited to 64 MiB. Allowing base64 expansion, up to three bytes lost at a UTF8 cut, and one terminal or empty part per logical file yields the safe bound:

```text
600 + ceil((4*ceil(134217728/3) + 4*600)/(400000-3)) = 1048
```

Shared physical pieces remain first-seen deduplicated, with exact full identity and ordered logical references. A logical whole identity is never presented as a Git blob that was not created.

## Source, task and storage are separate

The full original INDEX is checked against the frozen source20/input, the exact PLAN252 case order and original 309 required runtime paths, installed snapshot authority, original retainer order, modes, identities, missing list and status. The complete wheel-source authority is reconstructed from root's real six-part carrier, not from a fabricated logical blob.

The returned original RETENTION must equal the separately pinned original log-payload bytes. The original registration uses complete pinned run/jobs/artifact metadata objects and an explicit job projection. The artifact object may be an exact slice from a complete artifact-list response; its parent and derivation proof belong to separate source admission, not a falsely claimed single-artifact endpoint response. The consumer's four fresh response bodies are independently returned raw and cross-bound to that original target and artifact.

Complete packet coverage can coexist with an incomplete original reference task. A complete sole FAILURE document is a complete diagnostic, not a complete selected-body set. Truncation or missing MANIFEST/RECEIPT is incomplete transport; malformed or conflicting framing is an integrity failure. None of these cases changes a failed actual consumer run into success.

The source20 files, package input, wheel and installed snapshot are descriptors in this output protocol. Complete ZIP/gzip/tar statements are statements made by the original CI consumer, not proof that HOSTED read the archive. The program never claims HOSTED obtained physical ZIP, inner tar, wheel or snapshot bodies. It does not execute a reference worker, compare numerical results or grant native/full-PyTorch qualification.

## Durable persistence and caller obligations

Each physical put follows this order:

1. Create the immutable body and verify the returned complete pin.
2. Await `onSeal` with that exact pin and its ordinal/kind.
3. Whole-read the same pin and compare the exact raw bytes and all three identities.
4. Advance to the next pin.

The callback must durably record the event before returning. A callback, write or readback failure throws `CustodyFailure` and immediately stops. Semantic error handlers cannot absorb it. Already journaled pins survive; loss of the actual return does not authorize another log GET, archive GET or reader replay.

Whole UTF8 output at most 550,000 bytes is saved as one physical blob. Larger output uses codepoint-safe parts of at most 400,000 bytes and a real complete manifest. The final BODY-INDEX and SAVE-RECEIPT may themselves use that representation. Their own pins are supplied by the awaited journal and final return; no self-referential fake pin is introduced.

Actual IO must have the exact explicit property:

```javascript
IO.evidence_cache_policy = {
  raw_body_cache_bytes: 0,
  functions_store_evidence_bodies: false
};
```

This is a reviewed caller attestation, not proof that an implementation honors it. The ordinary cached authoring bootstrap IO is used only for SOURCE authoring and is not admitted for actual evidence. Root must provide independently reviewed no-cache IO and an external durable once reservation before any actual invocation. Ref publication remains root's responsibility.

## Future real binding

CONTRACT.json lists the exact new registration, target and spec fields. A future separately sealed registration must identify the real consumer run/job/head, its actual workflow and whole bound 69b0 input. It retains genuine run/jobs metadata and an explicit selected-job projection. The original reference run/artifact registration and exact log RETENTION source are separate authorities.

The future input replaces the six null binding fields with these real authorities and changes its status to BOUND_REAL_CONSUMER_METADATA. Capture remains a separately supplied sole pin. A future entry must load and verify this exact program, that exact complete input and the root reservation. No bound entry has been created here. A lost return means CLOSED_NO_RETRY, with later work limited to saved immutable pieces.

## Memory and scope

No evidence is written to functions.store or a global cache by this program. Complete groups are decoded and persisted individually. Logical files are reconstructed one at a time; their raw buffers are not accumulated into the result object.

The complete wrapper, terminal, packet metadata, fixed wheel source, encoded logical body, decoded bytes and hashing buffers can overlap. The 64 MiB terminal, 128 MiB wrapper, 64 MiB original logical-file and 128 MiB aggregate return gates are logical limits, not measured RSS or a guarantee of hosted memory fit. A future caller must assess the concrete IO and execution environment.

The original reference 45-minute job, 300-second worker, 210-second retention and 60-second upload budgets are unchanged. The original consumer's 1200-second, 2 GiB archive and 5 GiB disk envelope and its 2 MiB packet budget are unchanged.

## Verification performed

The predecessor source and input received 67 direct static relation checks. The final UTF8 catch successor received 14 direct full forward/inverse and interface checks; its complete three identities were verified. The derivation includes the entire new source/input, thirteen complete source authorities, all three inherited regions with complete before/after text, and eight Python-to-JavaScript semantic relationships. Nineteen unique physical SOURCE bodies totaling 2,779,730 bytes were verified, including all six wheel-source pieces.

Only twelve tiny pure metadata cases were run against the newly authored packet-collection helper: ten cases/32 assertions on the first explicit helper version, then two cases/four assertions for the final negative-zero guard. The first closed suite was not replayed on the final helper. Those cases used a fixture-only JSON.parse shim; they did not call the real strict JSON, packet or gzip library, any factory, the integrated reader, a saver, an IO callback, Python or actual evidence. Their complete helper sources and version identities are recorded.

Whole candidate syntax compilation did not invoke the resulting factory. Independent peer review is pending. No actual behavior, memory fit, archive availability or numerical result is claimed.

## Independent-review correction

UTF8-BINARY-CATCH-FIX.json preserves the complete previous source/input and all thirteen previous package files under before-utf8-binary-catch-fix/. Independent review identified that need() prefixes two UTF8 failure messages. The catch now accepts exactly the three error strings emitted by that unchanged helper, so valid binary/base64 originals are not rejected. All unrelated exceptions still propagate. Only this one program literal and the input program field changed. No factory, UTF8 helper, fixture or actual entry was called for this correction.
