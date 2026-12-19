# Fixed Bool25 window 1 original receipt custody

This isolated workflow preserves the complete original log of job155725689462 and the22 original metadata files that its log does not fully contain. It is fixed to run50469059923, attempt1, head36d210adf67441623f4514cfc8145156dd431588, and receipt artifact17305098098. The original run and both original jobs completed successfully. The dedicated connector's Transport closed observation is retained verbatim in original-dedicated-log-failure.json.

The original writer emits its window1 inventory, the18 complete original files at global ordinals188 through205, and its final result. Its workflow saves workflow-context.json only to disk. The19 other local metadata files belong to window0's emission range. Therefore a complete window1 log is necessary but does not supply all of window1's own receipt metadata.

## Two independent acquisition steps

The log step requests only the fixed original job-log redirect. It downloads the complete object through EOF with identity content encoding, retains the original32MiB whole-log bound, checks a supplied Content-Length, requires lossless UTF8, and stores the full file without parsing its contents. The API credential is absent from the redirected object request. Temporary signed URLs and credentials are excluded from reports.

The metadata step downloads only the fixed30646374-byte window1 ZIP with SHA256 addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0. The complete original ZIP and downloader modules remain byte-for-byte unchanged. The ZIP reader checks its exact209-member population, central and local headers, descriptors, CRCs, complete member hashes and EOF. It verifies all187 original selected bodies inside the ZIP, and exports only the22 fixed metadata paths: the original19 local records plus export-inventory.json, result.json and workflow-context.json. All original source pins and window1's18-file inventory are checked against the complete current ZIP bytes. The one existing oversized application/report.json exception remains tied to its exact original manifest, path, byte count and SHA; metadata files do not use that exception.

Both steps read the complete fixed official run/jobs/artifacts objects before acquisition and after the primary payloads have been frozen remotely. Each step has its own output directory and result. The metadata step can run after a log-step failure once source admission has succeeded. An acquisition failure preserves the original error, complete partial file records and every successful remote payload readback. No archived program, native image, Torch process or original application is run.

## Explicit transport budgets

Each original file is split into consecutive675000-byte raw pieces and represented as canonical base64, at most900000 characters per payload. Every immutable Git blob is read back in full and checked against its raw byte count, SHA256 and Git blob SHA1. File intervals, complete file hashes and physical file states are checked before and after transport.

Each transport partition contains at most32 payloads. Its full base64 text plus the complete partition index must fit32MiB. The final partition also includes the complete collection index in that same bound. Every index is at most900000 bytes.

The log mode allows at most two transport partitions and35,651,584 total raw evidence bytes, including the unchanged33,554,432-byte original-log maximum and2MiB of current custody evidence. The metadata mode allows at most four partitions,67,108,864 original metadata bytes and69,206,016 total raw evidence bytes. These are independent new transport profiles. Their combined sizes are not represented as passing one original32MiB export. All12 original application/export limits, the64MiB ordinary member limit, its one exact existing exception, and the384MiB whole receipt expansion limit are preserved.

The original global41,244,248-character export failure remains a failure. A successful log or metadata relay grants complete-byte custody only. It does not recompute the Bool25 numerical/Owner qualification, prove the original archived image bytes on the host, or replace the original window0 receipt. The metadata transport excludes all187 original application bodies and the full ZIP bytes; the producer records its complete ZIP verification and headers separately.

## Sources and execution

capture.py derives its download, Git-blob readback, physical-file and strict JSON helpers from the previously published completed-job log custody producer. receipt_metadata.py keeps12 complete parent definitions unchanged and makes26 exact reversible edits in the two original inventory/window validation functions. Its new receive_metadata function selects the exact second window and the22 metadata files. The complete original writer, workflow, contract, source lock, prior failed global inventory, diagnostic and official metadata are fixed inputs.

The workflow first hashes every complete source file and compiles the Python sources under CPython3.12 -I -S -B. The two acquisition steps each accept only --source-lock-sha256, --output and the fixed --kind log or metadata. There are no repository, job, artifact, URL or arbitrary-source CLI arguments. GH_TOKEN is scoped to the two acquisition steps. The producer permits only fixed official reads and same-repository immutable Git blob creation/readback; it contains no ref, tree, commit, dispatch, comment or rerun mutation.

The output prints only each small complete collection locator. Both local evidence directories are uploaded even when an acquisition fails. The extracted ZIP and its187 original bodies stay in a separate runner cache outside the uploaded evidence root.

This package is source preparation. Python compilation, network acquisition, complete-log custody and metadata-ZIP custody have not been executed by its author. Their actual results must come from the new workflow and independent complete-byte reception.
