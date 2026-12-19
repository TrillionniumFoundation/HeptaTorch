# Original Adam16 failed application: complete artifact receipt

This package preserves the exact original application ZIP for run 50498695624, head a7a029babf953cef2336aef795b95ece3a129156, attempt 1. The later read-only relay is run 50506952078, job 155842527581, head 11022f140029f4e77aac5a23a0658cd97f17f0dd, attempt 1. No application, compiler, native process, Torch process, or CI run was repeated by this receipt.

## Received data and original outcomes

The original ZIP is 1,732,762 bytes / SHA256 c61bc1d465128c0c4c476a63f2f2319abcd2b60d9125884fc0d62716352a6b39. The fixed original ZIP, both ZIP members, gzip/TAR structure, all 310 members and every selected case payload were checked by the unchanged frozen host. All 32 cases have all seven original files saved losslessly: requests, responses, stderr, post-EOF stdout, transport, frame journal, and original report. Every immutable output was fully read back. The other complete TAR members remain in the saved ZIP, with complete member identities in the host report. Binary files are explicitly stored as canonical Base64 representations; their original binary identities remain separate from the representation identities.

The complete original wire census is 9,988 request frames and 9,988 response frames. All 32 wire interpretations succeeded and no original native response has a nonzero error code. Original outcomes remain exactly four PASS_PUBLIC_NATIVE_OBSERVATION and twelve FAIL per image. A native observation PASS does not establish a successful full Torch comparison. The original application qualification remains HOLD.

## Host interruption and explicit resumption

The first host cell g18:339 stopped making visible progress after A/03. The parent authorized terminating only that hosted receipt. Its in-flight outcome is UNKNOWN, with START, actual inputs, the complete A/03 checkpoint, and all earlier case receipts retained. No original application failure was changed. The separate resume-v1 writer first read back all three previously persisted ZIP pieces and all four completed cases, compared every original byte and the complete original interpretation, and then wrote only the remaining 28 cases. Its immutable IO calls have a 45-second unknown-outcome boundary. The final count of create calls is not a count of newly unique Git objects.

## Exact observed failure

All 24 original FAIL reports identify the original observer assertion `lazy step uses current default and existing state keeps actual dtype`. The original public default getter reports dtype 4. The first mismatching lazy step Tensor is dtype 0, element size 4, scalar shape, numel 1, and logical bytes 0000803f. Within the original combined predicate, only dtype equality fails; shape and numel equality pass. The public STEP command itself returned success. The case expectations and the original assertion were preserved.

Every original parameter in the sixteen-case fixture is F32. The independently published 3884 step32 profile instead uses F64 parameters and has no identical complete old case object. Its success is not transferred to these original twelve failure profiles. The separate HIA source audit and the later complete original16-on-3884 experiment address the implementation boundary; this receipt does not claim corrected numerical qualification.

Wire ordinals below are zero-based; original journal frames are one-based. A and B have identical relevant failure-field values.

| Original case ordinal | Complete case name | Parameter | Metadata wire / journal frame | Actual step | Expected step |
|---|---|---:|---:|---|---|
| 1 | adam_ordinary_defaults_f64_f64_f64 | 0 | 111 / 112 | 0 (F32), 4 B | 4 (F64) |
| 2 | adam_ordinary_defaults_f64_f32_f64 | 0 | 111 / 112 | 0 (F32), 4 B | 4 (F64) |
| 3 | adam_ordinary_defaults_f32_f64_f32 | 1 | 195 / 196 | 0 (F32), 4 B | 4 (F64) |
| 5 | adam_amsgrad_defaults_f64_f64_f64 | 0 | 119 / 120 | 0 (F32), 4 B | 4 (F64) |
| 6 | adam_amsgrad_defaults_f64_f32_f64 | 0 | 119 / 120 | 0 (F32), 4 B | 4 (F64) |
| 7 | adam_amsgrad_defaults_f32_f64_f32 | 1 | 214 / 215 | 0 (F32), 4 B | 4 (F64) |
| 9 | adamw_ordinary_defaults_f64_f64_f64 | 0 | 111 / 112 | 0 (F32), 4 B | 4 (F64) |
| 10 | adamw_ordinary_defaults_f64_f32_f64 | 0 | 111 / 112 | 0 (F32), 4 B | 4 (F64) |
| 11 | adamw_ordinary_defaults_f32_f64_f32 | 1 | 195 / 196 | 0 (F32), 4 B | 4 (F64) |
| 13 | adamw_amsgrad_defaults_f64_f64_f64 | 0 | 119 / 120 | 0 (F32), 4 B | 4 (F64) |
| 14 | adamw_amsgrad_defaults_f64_f32_f64 | 0 | 119 / 120 | 0 (F32), 4 B | 4 (F64) |
| 15 | adamw_amsgrad_defaults_f32_f64_f32 | 1 | 214 / 215 | 0 (F32), 4 B | 4 (F64) |

## Reading without another archive decode

`source/stored-reader.js` exposes `createAdam16StoredReceiptReader(U, UTF8, codec, parseJSON)`. Its `complete`, `oneCase`, `text`, and `binary` methods read immutable saved output parts and verify every complete identity. They do not decode the original compressed log, ZIP, gzip, or TAR again. The complete host result, all per-case original files, all interpretations, the explicit-resume result, and every complete source/edit ledger remain available through the publication roster.

`diagnostic/replay.js` exposes `replayAdam16ActualFailureFieldDiagnostics(ready, U, readBlobRawString)`. It independently replays the small public-field reader against each of the 24 already-saved complete interpretations and compares each full diagnostic byte-for-byte. It does not execute archived code or native processes.
