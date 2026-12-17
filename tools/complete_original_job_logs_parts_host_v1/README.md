# Complete original failed-job log join

This isolated hosted receiver consumes the complete output of `tools/complete_original_job_logs_parts_v1`. It leaves both shared transport hosts unchanged.

## Inputs and execution

Load the whole pinned module with `await loadCompleteOriginalLogParts(readText)`, where `readText(path)` returns every original UTF-8 byte as a JavaScript string. The loader checks every fixed/current source before and after loading, replays all complete source/workflow inverses, and returns the strict JSON parser, UTF-8 codec, transport API and complete join.

The sole profile is `originalLogsV1`. Every prepare or part input uses `{profile, contractRaw, binding, run, job, artifact, log}`; `binding` identifies the actual receiving run, attempt and immutable head. A part additionally supplies its `index`, the complete `manifestRaw`, and `preparation`, which is the entire original input to `receivePreparation`. No cached proof is accepted in place of the original official metadata and log.

Call `join.receive({profile, contractRaw, binding, manifestRaw, preparation, getPart})`. The asynchronous `getPart(index)` returns the whole original input to `receivePart`, including the complete official part log and official run/job/artifact objects. It may omit `preparation`: the reviewed transport overwrites it with the externally bound original preparation. Every actual part job and artifact must be distinct, successful and bound to the same receiving attempt/head. A failed aggregate run does not invalidate an independently successful part job; it also cannot supply a missing or failed part.

The join privately reconstructs every one of the17 original files and returns only after all declared parts, the whole bundle, every entire file and the global SHA/EOF agree. It then validates the exact original58,737-byte manifest, six original source snapshots, eight complete raw before/after API responses and both original raw failed-job logs. UTF-8 is strict and roundtrips every byte, including any BOM and LF. Original API JSON uses the lossless parser: finite decimal tokens remain distinguishable from integer tokens, and unsafe integers retain their full lexemes.

## Preserved transport and meaning

The exact existing1MiB intervals,16KiB zlib/base64 chunks and2MiB encoded-output ceiling remain. The artifact has one bounded64MiB complete-file stream and at most64 parts. Twenty-three whole original shared transport helpers and thirteen whole original capture metadata helpers are retained. The remaining `records` helper has one explicitly declared whole-function inverse for the timestamp-boundary BOM parsing view. The new population mapping is specific to the original17-file direct capture ZIP; it does not reuse another experiment's file-count or qualification assertions.

The output keeps the original native16, native8 and capture conclusions as failure. It distinguishes all17 decoded original files received by this host from the original compressed ZIP/HTTP wire and original compressed log streams, whose bytes the host has not received. The fixed CI receiver authenticates the whole source ZIP and every member; the host separately checks every returned original file byte. No archived source, native image, compiler, Torch, or original workflow is executed.

## Controls and limits

The hosted source controls exercised one complete1MiB stored-zlib payload through all86 original16KiB chunks, one full synthetic17-file declaration and a synthetic successful preparation under a failed aggregate run. The original forty altered or incomplete inputs remain rejected. Sixteen additional timestamp-carrier and strict-JSON controls are rejected; the complete control report has seven positive cases and fifty-six rejected cases. Synthetic declarations do not supply the actual original manifest or raw log bytes. The finite report explicitly records that actual recovery and original log receipt are still pending.

The loader can rerun the same controls with `{verifyControls:true}`; it requires the complete resulting report to equal the saved whole control report. Default loading verifies source identities and complete inverses without repeating that optional finite replay. The final real join has no partial-log success mode.

## Timestamp-boundary BOM parsing

Both `receivePreparation` and `receivePart` pass the original entire log to
`records`. Its parsing view recognizes exactly one U+FEFF at a line boundary
immediately before the existing ISO timestamp grammar. It does not remove BOMs
from JSON payload values, untimestamped lines, malformed carriers or repeated
BOM prefixes. The original input string, complete log identity, line numbering,
decoded payload bytes and all seventeen original members remain unchanged.

The complete known short-discovery sample (2,603,567 bytes,
SHA256 `924cb30eb3966d996eab7b87e5e4ee4027dd9e41251f9440bb465b1c606aa56b`)
contains carrier BOMs on lines1 and1386. The old parsing view missed the
line1386 chunk; the corrected view returns all210 records while preserving
the other209 records and their exact line numbers. This is a demonstrated
carrier risk from that original short sample, not an asserted failure of the
new original-log-parts workflow.

The actual successful preparation50171331999/job154719863046 was independently
received with both old and new parsing views and the complete results matched.
Its entire146,372-byte manifest declares17 files,36 parts and36,773,862 bytes.
This receipt does not supply the original complete payload or either failed
native log; the full parts and join remain separately required.
