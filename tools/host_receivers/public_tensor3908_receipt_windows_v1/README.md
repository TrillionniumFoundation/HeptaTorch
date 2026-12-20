# Tensor3908 fixed two-window host receipt

This package is SOURCE-only. It does not read the two new job logs, receive an original stream, create a START, download an artifact, open a ZIP/TAR member, run native code or Torch, or qualify the application.

## Fixed evidence boundary

The producer is the unmodified source at 82683624aa7a56ddc1a3e6b73cb0437d64e15f7c: run 50582945112, attempt 1, workflow 461031868. Window 0 is job 156079903492 and window 1 is job 156079903674. Their complete final run/jobs/artifacts/log identities are deliberately pending. Root owns the first complete log reads.

The earlier receiver run 50570877795 remains failed. Its complete artifact is 17347049206, 4,757,234 bytes, SHA256 4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7. That ZIP contains 188 original members, including the 158 selected original files (33,880,354 bytes), the original proposed 175-file inventory, and controls/receiver metadata. Whole ZIP byte reception cannot substitute for original member decoding or application semantics.

Each successful new producer window exports exactly nineteen files: four 675,000-byte ZIP intervals (the last interval is 32,234 bytes) and the fifteen profile JSON files. All top-level original twelve-field chunks, the complete inventory and the final EOF must account for every stream. Each original window remains limited to 4 MiB encoded including its inventory. The host limits remain 1 MiB per original zlib stream, 675,000 raw bytes per file part, 16 MiB per complete file, 64 MiB total decoded bytes including inventory, and 256 maximum exported files.

## Source and API admission

load.js has one entry:

    await loadTensor3908TwoWindowHost(request, readRaw, environment)

readRaw(pin) returns the complete UTF8 Git blob string for an exact {blob_sha, bytes, sha256}. The loader checks all twenty-two fixed sources in deterministic input order, verifies both identities, and adds its own exact source pin. It instantiates the unchanged Strict12 records/decodeChunks, base64/zlib codec, lossless JSON, strict UTF8 and incremental SHA256 modules. The old 16,936-byte caller is retained as a complete historical input.

The default request is {mode:"pending"}. This runs complete source admission and JS parsing, with no actual official read, publication, state mutation or decoder call. The complete pending result is frozen in evidence.

Actual requests need environment = {tools, load, store}; these are the supported Git blob tools and persistent task state. No filesystem, network endpoint, workflow tool, ref mutation or archive execution is used. All mutation operations are same-repository immutable Git blob creates only.

## Root-controlled one-window execution

activation-templates.json supplies exact field schemas; every null is a required future identity, not a passing receipt.

1. Root freezes the complete new official run, jobs, artifacts and this window's full original log. Both exact jobs, all five named source steps and both exact output artifacts must be complete and successful. Whole original official objects are retained.
2. Freeze bare_input containing the four official pins, the exact fixed profile and complete host source pins from the pending result.
3. Root publishes a GO that binds that entire bare input and host source set.
4. Freeze and fully read back the durable START containing the bare input, GO pin and real GO publication commit.
5. Invoke the exact window request once. Do not reopen a completed, failed or unknown window.

The executor has independent instance and persistent per-window guards. It reads START before any original job log, records STARTED before decoding, and preserves source admission, thirteen actual CPython controls (four acceptances and nine refusals), every whole metadata file, transport inventory/proofs and every whole binary interval.

The original binary ZIP parts are never decoded as UTF8. Their complete bytes become canonical base64 text of at most 900,000 characters, are Git-published and independently read back in full. Metadata stays exact UTF8 JSON text with lossless seven-field physical records. The old 175-file inventory and all 158 expected identities are retained and checked against the fixed original contracts and producer ZIP receipts. No old payload is executed or assumed to have been independently expanded by this host.

Each Git publication records complete bytes and expected identity before create. An unresolved create/readback never causes automatic repeated mutation. A later explicit same-blob recovery performs a read-only identity probe. Every complete missing-content or mismatching tool response is retained. Success and failure preserve all completed output pins, original error/stack and IO records. Final IO after the last outer readback is returned and held in persistent state; recursive self-recording is not claimed.

## Saved-parts-only complete ZIP join

After two actual window terminal receipts exist, Root may freeze a separate join GO and START, then use mode "join-eight-published-parts-once". Join reads those full receipts and the eight saved canonical base64 blobs, one at a time. It verifies all original interval identities and incrementally computes exactly 4,757,234 bytes / the fixed whole SHA256. It never reinflates original transport streams, allocates a whole ZIP buffer, reads old application members or runs archived code.

The resulting scope is complete original ZIP bytes only. Original failed/global-limit statuses, ZIP-member decoding, original application numerical/Owner qualification and native/Torch execution remain separate.

## Source verification and history

The replay includes full original R/D/Z writer sources and all current fixed producer inputs. The source reviewer checks real API and field connections, whole pins, source-only pending execution and finite synthetic IO/guard controls. These controls call only mock tools and do not construct passing actual window receipts.

One author pending replay failed because its cache lookup used bindings_raw instead of the existing binding_raw store key. The complete error and one-line reader correction are retained; no production source changed. A separate long authoring call was aborted before dispatch and wrote no source.

All new namespace files are additions. The old caller, producer, codecs, profile, source limits and old application/native files are unchanged. Complete source additions, original before-images and exact inverse records are in source-derivation.json. Parent evidence and new SOURCE checks do not establish actual transport or numerical PASS.
