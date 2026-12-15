# Original F64 packet failure: read-only evidence recovery

This independent workflow reads only the original failed run 49486911778, attempt 1, job 152343781186 at 015ec39204ee4882778745b58077711e5be5c94a. It does not execute the candidate, Torch, a compiler, SOURCE controls, or a test. The former run remains failed. The actual last returned status is still unknown until its original response frame is recovered.

The exact primary artifact is 16856214237, named f64-view2077-original1124-49486911778-1, 788981579 bytes, SHA256 4a3f33538b10b4c32cd503a479a884df8a26c36bb8d97137c3e460c37f225455. Two ordinary download-tool observations returned UNKNOWN with no URI or byte content; they are preserved separately and are not called again by this proposal.

## Complete input and selected scope

The controller uses three fixed metadata GET paths and the one fixed original ZIP GET endpoint. It requires the original completed failure, exact failed step 11, exact run/head/attempt/job and artifact metadata. Redirects are explicit and bounded; authorization is never forwarded to a signed storage URL. Only storage hostnames are recorded. No token, authorization header or temporary URL is emitted.

The ZIP is streamed to a new file and fully size/SHA checked. The published 21748-byte bounded ZIP/PAX reader is unchanged. It validates the full manifest, SHA256SUMS, all original TAR entries and file hashes, modes, owners, exact nanosecond timestamps, padding and EOF. The entire TAR is streamed; it is not expanded to disk. Symlink and hardlink metadata are checked without following or creating links.

Only the complete native/packet-controls subtree and native/report.json are retained from the TAR. The selection is bounded to 256 regular files and 64MiB. It requires both original frame streams, original transport.json, owners.json, maps.json, finish.json and observation.json. Every additional regular file under that exact prefix, including all Owner compressed bodies, is included. The original native report must match the already recovered complete 5353762-byte report and its exact SHA. The full original archive manifest and SHA256SUMS, plus original run/job/artifact JSON and the complete transport result, are also retained.

## Resource and output boundaries

The transport retains the former 900-second CPU, 1200-second wall alarm and 512MiB address-space limits, Linux isolated CPython3.12 and the original actual-disk gates. It does not require or simulate the product's execution environment.

A new lossless XZ carrier contains all selected original roles. Every role keeps its complete byte length and SHA256; compression cannot change the recovered original bytes. The role header is capped at 1MiB, at most 512 roles and 192MiB of complete role bodies. Compressed output is capped at 64MiB before writing. Preset 1 compression is used; replay has a 32MiB decoder memory bound and a hard total decompressed-byte bound before parsing. It rejects extra XZ streams, trailing bytes, incomplete fields and any role mismatch.

The controller independently decodes the new carrier and rechecks every original role before reporting success. If its compressed size is at most 8MiB, every byte is also emitted in 8192-byte base64 log frames with individual and whole hashes. Larger complete carriers are explicitly marked artifact-only; no truncated log is represented as complete evidence. A separate small diagnostic artifact always carries the full carrier, role manifest and original metadata. The workflow's ordinary artifact upload writes only that new diagnostic artifact; repository permissions remain contents:read and actions:read. No ref or repository object is written.

## Receiving evidence

receive_log.py accepts the complete original new job log plus its run/jobs API JSON, the actual new head and the frozen config and carrier.py. It validates the new successful push identity, all original artifact pins, contiguous complete parts, whole compressed identity and the final frame. It then uses carrier.py to decode all original roles into numbered files with a complete role mapping. A log marked artifact-only must instead use the complete uploaded carrier through carrier.py.

The decoded bytes are evidence from the original failed run. Replaying the carrier grants no new product or numerical qualification. The original expected status4 predicates and the 1124/1175 plan remain unchanged. Determining the actual status and Owner rollback from the restored frames is a separate read-only analysis.

The full controller before/after and exact inverse are included in the review bundle. The unchanged ZIP reader, all new source bodies, config, workflow, receiver and meaningful transport fixture checks are frozen separately. Local fixture results are transport-development evidence only.
