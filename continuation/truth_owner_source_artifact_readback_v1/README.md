# Six complete truth Owner SOURCE originals

This independent workflow recovers the six large SOURCE reports that were represented by INDEX_ONLY records in the successful source job. It reads only artifact17764527175 from run51574868040, attempt1, head0297d468ce9e0e5fb1c9b5725e481471aa4979c0. The exact source job159402256524 must be completed/success. The entire run is allowed to retain its queued native job; no native status is changed or inferred.

The declared artifact is truth-readonly-owner-source-51574868040-1, 57,929,136 bytes, metadata digest sha256:d0cd9a74db4010fb7e42b753f926ed6acc9799b64a2e0a55e2931a397badc05c. Selected range reads do not verify the entire ZIP digest. Each of the six selected originals instead has an independently fixed complete byte count, SHA256 and Git blob identity in input.json.

## Exact originals

| Original suffix | Complete bytes |
| --- | ---: |
| `run/report.json` | 5,278,225 |
| `run/truth-source/report.json` | 772,178 |
| `run/repair/REPORT.json` | 881,466 |
| `run/readbacks/truth-source.json` | 1,218,448 |
| `run/readbacks/repair.json` | 771,178 |
| `complete-file-inventory.json` | 5,001,203 |
| Total | 13,922,698 |

Every original is recovered through the unchanged a254e51 range reader and checked in full before any Git object is written. JSON is never parsed and rewritten for storage. Strict UTF8 slices retain original whitespace, escapes, integer text and every byte. The complete original files remain in the always-uploaded artifact.

## New immutable storage

The six originals produce exactly 38 segments of at most 400,000 bytes, ending only at UTF8 code-point boundaries. Each segment is POSTed to the fixed TrillionniumFoundation/HeptaTorch /git/blobs endpoint and then completely GET-read from its expected SHA. Base64 decoding, bytes, SHA256, Git identity and the exact original string must all match. Complete originals are reassembled from those actual Git readbacks and must again equal all six fixed identities.

The small immutable manifest is also POSTed and completely read back. At most39 POSTs and 39 GETs are permitted, with no retry. A failed object cannot be retried inside the process. A previously verified identical object may be reused only when its complete raw bytes match. No refs, commits, trees or contents endpoints are written.

The six full-file identities in the manifest describe the original byte sequences; this program does not create six additional large whole-file Git blobs. Consumers must join each ordered parts array by its exact offsets and validate the resulting complete original identity. Every part has a proposed repository path and immutable blob pin, ready for the root publisher to add to a tree. The program itself writes no refs.

## Actual execution gate

The ARM workflow first runs the original 12 range/transfer SOURCE controls and 13 targeted controls of the same BlobPublisher implementation with an in-memory HTTP adapter. The new 13 contain 3 positive and 10 refusal cases, including multibyte UTF8 boundaries, whole POST/GET roundtrip, wrong identities, failed requests, oversized responses, redirects and a non-blob route. These SOURCE controls perform no HTTP and receive no token.

The capture process repeats all 25 controls and compares its complete source report byte-for-byte with the preceding same-job report. It then checks three complete metadata responses, obtains one artifact redirect, and opens one original RangeFile session. All bounds and failed-attempt accounting are inherited unchanged. Selected suffixes must be unique, whole CRC-checked members. All six source identities are required before immutable publication.

The current detached checkout, fixed program/input/reader identities, exact job context and sibling source/capture roots are bound explicitly. The immutable helper is frozen at retained/read_original_reports.py as the exact original 36,491 bytes; shared old paths are left unchanged.

## Unchanged limits

| Resource | Bound |
| --- | ---: |
| Single range | 32 MiB |
| Reserved range response transfer | 128 MiB |
| Range attempts, including failures | 256 |
| Range cache block / total cache | 1 MiB / 12 MiB |
| ZIP entries | 200,000 |
| Complete selected member | 16 MiB |
| Aggregate selected bytes | 64 MiB |
| API request/response | 2 MiB |
| Shared SOURCE plus capture stdout | 2 MiB |

Failed HTTP range attempts retain their full original reservations and are not retried. Git API calls also reserve count before I/O, use a no-redirect opener and never retry. There is no log request, old artifact session or native/Torch reexecution.

## Workflow and outputs

The workflow is .github/workflows/hia-truth-owner-source-artifact-readback.yml, job truth-source-originals on ubuntu-24.04-arm. It has a 60-minute job ceiling, 5-minute SOURCE step and 50-minute capture step. Only capture receives GH_TOKEN; job permissions allow Actions metadata/reads and contents writes, while the program restricts all mutations to immutable blob POSTs. Both command exit codes are preserved after retaining stdout and stderr. The complete scope is uploaded even on failure.

The program has source and capture modes. Both require --repository, --input, --input-sha256 and --output; capture also requires --source. The fixed input SHA256 is 72d22d1b5997549c9424df8903edba38d8386799e819354e93151c9dfe51f819. The root is .truth-source-originals-current, and source/capture are sibling directories under RUNNER_TEMP/heptatorch-truth-source-originals-RUN_ID-ATTEMPT.

The console contains only a complete small manifest, with all original part pins and actual readback receipts, or a bounded failure record. Full metadata bodies, source controls, six selected raw originals, raw UTF8 segments, complete Git API replies, transfer reservations and errors remain in the artifact. The final success predicate is PASS_COMPLETE_SIX_SOURCE_ORIGINALS_IMMUTABLE_GIT_PARTS.

At authoring, actual CPython 25, archive range reads and immutable original transfers remain pending this new Actions job. Hosted byte checks and peer review do not grant those results. Original SOURCE success remains SOURCE success; all native, Torch and full PyTorch qualification fields remain false.
