# Original case12 complete critical-report host receiver

This hosted JavaScript package adds the exact `case12criticalv1` profile for `hia-scoped-main-typed-triangle-case12-report-parts.yml`. It receives the original bytes recovered from run 50189122540 / job 154781553865 / artifact 17193000421. It does not execute Python, HIA, a native image or Torch.

The producer contract is fixed at **328,045 bytes**, SHA256 **1d705b243d3c00bd62e34811e6086a0d8b030e4737dbbf43f1a0f6dd84451bb6**. Any producer change requires an explicit complete new contract review and pin. The receiver accepts no current-branch approximation.

## Construction and interface

`receive.js` contains `createBoundedBundleReceiver(identity, codec, parseJSON, streamingSHA256)`. The identity, complete zlib/base64 decoder and lossless JSON factories come from the unchanged `dependencies.json`. The unchanged `streaming-sha256.js` returns its incremental SHA256 factory.

Use the explicit profile `case12criticalv1` and the entire committed producer contract with the original API run/job/artifact records, immutable receiving head, attempt and complete original job log. The preparation must actually have succeeded before any part or empty-file result is accepted. Each part must have its distinct successful original job, finalized artifact, complete log, exact index and the complete original successful preparation inputs.

`receivePreparation` validates the full manifest, prepack census and final inventory. It does not claim that payload bytes have been received.

`receivePart` validates one complete original interval. `readCompleteFile` requires every complete covering part and validates the whole requested file; its proof keeps `whole_payload_received=false`. `assembleStream` revalidates every original part, bundle and file through complete EOF before claiming a whole transport result. The `getPart(index)` callback must supply the entire original input object, not a cached proof or hex-only object.

The eight existing public byte-receiving functions remain byte-for-byte identical. The original codec, lossless parser and streaming SHA256 source bytes are unchanged. Existing profile table entries remain unchanged; this package does not claim a newly executed positive fixture for them.

## Exact scope and both source gates

Every actual preparation and part log must contain both complete source-admission records in order: the unchanged original 18-pin cold receiver gate with its two source records and four archive-copy edits, followed by the new 26-pin gate with its two source records and unchanged 29,907-byte cold validator. Every field of both records is checked, including the explicit no-execution flags.

The manifest must declare exactly **66** complete critical TAR files and **3** original ZIP metadata files, with their original roles and whole identities. The 16 case12 JSON reports, canonical 16-case stream, four native/pure streams, four archived source files, full admitted 2,877-function HIA source, five ELF files and original cold reports remain separately bound. The two original controller links retain their 7,200-second deadlines.

All 336 original inner streams must remain in the complete prepared artifact inventory, and the unchanged cold-report proof keeps its 112-process and 114-paired-file denominators. Their bytes are not all exported to the host. Full Owner CAS bytes are also outside this critical-report transport scope. No numerical, Owner or private-reference execution is inferred from receipt of the manifest.

## Complete log population

Every parsed original JSON record carrying a binary codec field must have the exact `COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK` status and a declared member. Wrong or absent statuses cannot hide an extra binary-looking record. The unchanged decoder then requires every exact chunk field, order, offset, extent, compressed identity, raw identity, base64 extent, zlib EOF and checksum.

The original version-2 population helper ignored an additional wrong-status row. The new source controls preserve that narrow counterexample and execute 24 refusals covering unknown/missing binary statuses or members and missing, reordered or altered source-admission records. They use explicitly handwritten records. They are not an actual successful case12 preparation or native run.

## Evidence and limits

`source-edits.json` contains the complete original receiver and all four source edits with recorded positions, complete forward replay, global inverse and position inverse. `controls.js` is the executable hosted source-control function; `source-controls.json` is its complete actual result.

Actual case12 report receipt remains pending. Publication of this package does not turn official run metadata into received report bytes, does not qualify public32/Owner69/current3379, and does not close the complete PyTorch rewrite.
