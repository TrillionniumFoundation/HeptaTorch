# Fixed Dptr metadata host

This package prepares a read-only host receipt for the successful metadata job 156063223818 in run 50577550262, source head 94e298b5d6efc00c36fc47bdf9d2c2642de398ee. The source producer read the existing native artifact 17344668147 from run 50565526262 / job 156025504997 at e40a5a28ec24898d6cdaec5b0925b8fc8e356282.

## Present status

The default host call returns HOLD_ACTUAL_METADATA_RECEIPT_NOT_STARTED. Source preparation reads 35 immutable source/official inputs. It does not reread the frozen job log, decode the inventory or a payload, publish a START, download an artifact, or execute native, Torch, Python, or archived code.

The frozen whole-log header observation binds 22 files, 25 file parts, 26 streams including inventory, 53 chunks, 3,172,533 raw bytes including inventory, and 522,628 encoded characters. These are source preparation facts. The original inventory and all 22 file bodies remain unreceived by this host until Root separately authorizes its single actual execution.

The full SOURCE review has 481 checks and 10 explicitly non-native refusal/failure controls. The default preparation has 1,576 source checks. The complete replay performs another 148 whole-source, exact forward/inverse, recovery-history, and output comparisons. A fresh replay read all 50 source objects / 2,728,093 bytes and reproduced the complete 364,698-byte output exactly. None of these SOURCE checks replaces actual metadata or native qualification.

## Entrypoints

Evaluate the complete pinned loader.js and obtain loadDptrMetadataHost.

    await loadDptrMetadataHost(inputRaw, io, {execute_actual_metadata_bytes:false})

input.json has null execution_start and root_authorization. The default return must equal complete-pending-result.json, including the complete source admission, all frozen header observations, all read rows, and zero codec counters.

For independent SOURCE replay, evaluate the complete pinned replay-source.js and obtain replayDptrMetadataHostSource.

    await replayDptrMetadataHostSource(replayInputRaw, readBlobRaw)

Use replay-input.json. readBlobRaw(pin) returns the complete immutable text for the exact blob, length and SHA. The replay also validates Git blob identity and refuses the original job-log blob. It reproduces complete-source-replay-result.json byte for byte using the lossless canonical writer in support.js. Complete source-review input, output, historical candidate failures, and all source edits/inverses are separate retained files.

## Root-only actual execution

Root must first review the complete source, publish its exact authorization and an independent durable START, and preserve both complete readbacks. Actual execution is not authorized by this package.

The actual input retains the exact schema/profile from input.json and replaces only its two null locator fields. The bare input identity covers the canonical object containing schema and profile, followed by a newline. Its current identity is 291 bytes / 259c3586b526a16ecf242244d34b3a4774c844eb9dbf8e05a45bb7d38da7d7c1.

execution.js exposes expectedStart(context). Its exact START includes profile, fixed inputs, bare-input identity, the fixed metadata tuple, and the frozen log identity. The separate Root authorization must have schema heptatorch.main3908.dptr-inline.metadata-host-root-authorization.v1, status GO_EXACTLY_ONCE_COMPLETE_METADATA, actual_executor root, the exact same profile/fixed inputs/bare input/log/tuple, prior_actual_attempt null, and both no_original_ZIP_or_TAR_decode and no_native_or_Torch_execution true.

Only then may Root call:

    await loadDptrMetadataHost(actualInputRaw, io, {execute_actual_metadata_bytes:true})

The frozen log is fetched once inside execution.js after both complete START and authorization readbacks. No GitHub log API, ZIP reader, gzip reader or TAR reader is used by this host. The guard is explicitly local to a runtime. A runtime replacement or unknown mutation must stop the original attempt; it must never be treated as permission to invoke the decoder again.

## Required durable IO

readBlobRaw(pin) returns a whole text object. capture(record) must synchronously preserve the complete record and must not return a Promise. snapshot() returns all original tool operations and complete error responses.

publishOriginal(path, Uint8Array, details) durably preserves the original bytes and returns an object with the exact identity {bytes,sha256}. readPublished(receipt) reconstructs and returns the complete Uint8Array. The host independently checks its full byte length and SHA after every publication, and retains every publication result and the complete IO.

The publication order is inventory, then each raw part before that whole file, then the whole-file receipt. There are 25 original raw parts, each at most 675,000 bytes, and 22 whole-file receipts. The whole-file call includes complete_saved_parts, so the sink may use the already saved parts instead of duplicating a large whole object. A canonical-base64 Git part stores both raw identity and the base64 blob/Git identity. The largest fixed metadata file is 2,687,657 bytes and is reconstructed through its four original parts. Empty stderr/stdout are complete zero-byte binary originals, not missing data.

Before any create, the outer IO must preserve full bytes or canonical base64 and the expected Git blob identity. An unknown create outcome is resolved by a read-only probe of that exact blob; no blind retry is permitted. Complete failed responses must be retained before throwing. The host retains the first publication/readback exception if capture also fails, keeps secondary capture errors separately, and never retries a failed publication.

## Bounds and exact joins

The original producer bounds remain 675,000 raw bytes per exported part, 1 MiB per stream, 4 MiB total encoded text including inventory, 256 files, 16 MiB selected original metadata members, 64 MiB total selected metadata, and 384 MiB total export raw bytes. The exact frozen population is smaller. All original headers retain their 12 fields, chunk text SHA, compressed identity, raw identity, continuity and EOF proof.

Twenty JSON originals use the unchanged lossless parser. Seven physical integers retain every original unsafe integer lexeme; no Number rounding or JSON.parse of physical facts is permitted. The two original empty stdout/stderr bodies remain Uint8Array values.

The semantic reader compares every source-before/source-after field, all six complete native official JSON copies, both official binding objects, all seven workflow-context fields, the full download result and all 22 current inventory rows. It reconstructs all producer result fields.

The complete archive manifest must contain exactly 4,616 rows. The native report selection is derived from that complete manifest and the unchanged original exporter source, including every original intended absence and failure/runner path. It does not reuse the old 1,071-member population. Both original window indices, their collection, every declared stream/range, all physical values and both full EOF records are joined in original order.

ZIP checks here concern all fields and geometry in the complete original producer report: 11 members, their original whole identities, central/local metadata, modes, flags, descriptors, offsets, sizes, and the complete producer claims. The host does not recompute raw ZIP CRC/deflate or open the original gzip/TAR. Current independent files retain nlink==1; archived source/output rows retain their original regular-file nlink>=1 domain.

## Qualification and retained history

A future successful host result is PASS_COMPLETE22_ORIGINAL_METADATA_ONLY. It preserves the original 7,376,856 > 4,194,304 inline-export FAIL. Native report bodies, application case bodies, ELF, machine stack, private environment, and source/image qualification remain unreceived or unverified here. native_qualified, source_image_qualified, and full_original_qualification stay false.

Earlier source candidates and exact full inverses are retained: durable part publication, first-error capture, deferred log read after START, the loader strict/default-parameter SyntaxError, and two reviewer constructor-anchor failures. The runtime-recovery record retains both unknown-dispatch source candidates, their complete expected bytes, and complete explicit 404 probes; neither candidate was blindly recreated. There has been no actual metadata START or payload decode.
