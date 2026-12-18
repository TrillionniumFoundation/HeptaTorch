# Preserve the original branch252 reference artifact

This workflow reads the completed reference run **50251042279**, job **154986201490**, from commit `38964dd5b1c2bb69e2bb860b7fa15644c9799719`. Its authoritative terminal is success: **252 cases and 756 backward calls**. It does not execute Torch, HIA, or a native numerical test again.

The fixed official artifact is **17206034707**, `heptatorch-branch252-fixed-torch-complete-originals-50251042279-1`, **698,953,419 bytes**, SHA-256 `8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946`. Two original connector download calls returned generic `UNKNOWN` errors without a reusable file reference. Their exact errors remain in the original terminal checkpoint. No cause, such as an undocumented size limit, is assumed.

## One independent file transport

The workflow uses the repository's standard read-only Actions credential and ordinary GitHub API reads. It checks the natural API quota, the completed original job, its full log, and the fixed artifact metadata before one bounded artifact download. It does not switch accounts, credentials, or proxies. The entire downloaded ZIP must equal the original size and SHA before it is accepted.

The fixed archive reader has already passed **2 positive and 21 negative real-file controls**, including complete ZIP/PAX tar, byte corruption, missing or duplicated members, paths, modes, links, CRC, truncation, and physical EOF. Its two original EOF defects and the first failed control report remain preserved at commit `7776a717ba2034ed0e50c236ab35fd5c0b4ac2b0`.

The transport runs that entire reader against the original archive. It streams all original member bytes, modes and links, verifies both archive layers, binds the original 19 source inputs and four original process terminals/resources/streams, and invokes the unchanged pure 252 reference API. The complete actual reference JSON is then gzip-compressed without changing any JSON byte. No sampled row or rewritten numerical expectation is used.

## Artifact layout

The small evidence artifact is uploaded first. It includes the exact actual reference report and its gzip, the complete reader result and selected original source/process records, all original member manifests, the original authoritative job/log, the transport sources and lock, all transport process records, and the full partition index. This is sufficient for the root agent to consume the full reference while the larger original file is transported separately.

The original ZIP bytes are split into six contiguous parts, each at most 128 MiB. The first five parts are 134,217,728 bytes and the last part is 27,864,779 bytes. Each part is read in full and then the complete ordered concatenation is hashed again against the original artifact. Each separately uploaded part carries the same complete join index. The original ZIP remains on the runner unchanged.

The small evidence tar explicitly excludes only `actual/download-process/stdout` (the raw original ZIP) and `actual/parts`; these bytes are in the six separate part artifacts. The small evidence archive alone is therefore not described as containing the entire original artifact. All seven output artifacts must be retained for complete original custody. A partial or mismatching download can still be partitioned and preserved, but its metadata marks `source_matches_expected=false` and the transport fails; it never gains reference qualification.

## Limits and trigger

The transport keeps one CPU affinity, nice 10, a 20 GiB free-space gate, a 600-second download limit, and a separate 600-second/2-GiB complete-reader limit. Its new workflow timeout is 30 minutes; none of the original reference's 120/7500/600/600-second stage limits are changed. The small deterministic transport controls only read and modify synthetic files and validate index/metadata rejection behavior. They do not pretend to be the real 252 report.

This initial transport is triggered exactly once by adding this new workflow on `main` with the commit marker `[branch252-original-artifact-transport]`. The push job additionally requires `refs/heads/main` and that marker. The manual entry remains available, but is not also dispatched for this run. Concurrency cancellation is disabled. The original reference workflow is unchanged.

Every failure keeps the original traceback, process records, available download bytes, parts and evidence through always-run packaging/upload steps. A successful transport only adds complete file custody; `candidate2962_qualified` remains false and no native or HIA result is inferred.
