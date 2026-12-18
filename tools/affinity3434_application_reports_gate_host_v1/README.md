# Complete original gate report host

This fixed host receives the whole report streams of run 50394965219, head 7e2ef959889d50360537aec4c8d26d58417471f3. Its producer is the separately published tools/affinity3434_application_reports_gate_v1. The original application run is 50383691952 at 39a1718248241ca58634e7f2abaada5dd75f2bfc. The fixed finalized gate artifact is 17268435533: 171,068,066 ZIP bytes, SHA256 4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7.

## Invocation

Evaluate load.js as an async function and call it with a whole immutable Git blob reader. The callback receives a fixed record with path, blob, bytes, sha256 and role, and returns the entire UTF-8 string. Every one of 24 immutable sources is read twice and compared in full. The identity implementation is embedded in the fixed loader before any external source is evaluated. The callable receive(args) is returned only after the exact factory and all 22 producer/codec sources have passed. There is no caller-supplied profile, receipt identity, source map, budget or source-admission token override.

args.complete_official must hold the entire original API JSON text for the receiving run, jobs and artifacts responses under run, jobs and artifacts. args.complete_job_log must hold the complete official job log text. The receiving run must be the specified successful completed attempt 1, with every receiving step and the finalized output artifact present. Queued, failed or partial receiving runs cannot produce a host receipt.

The returned object includes report, complete_received_bytes and complete_received_JSON_texts. Preserve all of them; do not replace an original raw report by a regenerated JSON serialization. Failed original input copies that are not parseable JSON remain whole raw byte arrays and are explicitly tied to their original READ_ERROR observation.

## Exact evidence boundary

The CI producer receives and checks the entire original ZIP, both ZIP members, the full gzip stream and every TAR member. It exports every application-join JSON copy plus the available original gate context and complete receiver proofs. This host reconstructs the original complete export inventory, every zlib stream, every selected raw file, all TAR header bytes, all archive offsets and original file metadata, and all original before/after official records. The host does not receive the 171 MB ZIP or unselected TAR payload bytes. It retains the complete fixed producer's whole-archive verification record without relabeling those absent payloads as host-received.

The manifest and the copied original source/image facts retain exact integer fields, including nanosecond values beyond the JavaScript safe integer range. The original source/image files are bound through the original complete archive census, the original join snapshots, the full actual binding report and the full qualifier report. A pre-custody run.json snapshot is retained separately from the later archived run.json.

The host checks all original compact summary values, all profile input facts and physical custody, the complete application.actual_qualification object, qualification.binding_identity, all shared gate phase reports and both image records. For a successful bounded original qualifier it reads actual counts from complete_comparison and checks its complete record populations. For original failed/missing qualification, actual counts remain null. Missing alone remains UNKNOWN. The original two failed application outcomes and failed combined join are preserved.

Only the gate artifact is handled. The other three application archives and final cross-archive certification remain UNKNOWN. No native process, compiler, Python, Torch, original qualifier, original join or HIA VM is run by this host. No unrestricted runtime or whole PyTorch qualification is inferred. The result remains HOLD even after successful complete byte receipt.

## Preserved code and limits

Sixteen complete transport/geometry helper functions are copied unchanged from the fixed earlier host; the donor's historical error-message prefix is preserved too. All five strict JSON, UTF-8, transport, inflate and streaming-hash dependencies are byte-identical to their frozen originals. No historical generic codec controls are rerun or inherited as a new execution claim.

The producer limits remain: 16 MiB encoded stdout, 16 KiB chunks, 16 MiB selected member/proof, 64 MiB selected original bytes, 96 MiB aggregate exported files, 128 selected originals, 32,768 TAR members and the original 8 GiB TAR bound. The final export inventory is counted explicitly as the producer specifies. Excess, unknown records, missing streams, reordered intervals, incomplete EOF or identity mismatches refuse receipt.

source-provenance.json records every source segment, all sixteen exact donor bodies and the complete original donor, plus six whole-source forward/global/coordinate inverse edits from the initial host draft. The original producer and application workflow are unchanged. Source-only review and loader checks are distinct from a future actual receive result.
