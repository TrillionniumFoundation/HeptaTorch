# Fixed public dtype failed-child hosted receiver

This host consumes the complete original twelve-field chunk export from run 50508787482, head fa7fe761d3d97650f60f9d0c93e56336972533a4, workflow 460530598. The actual job is resolved only from that completed run's whole one-job response. The original dtype run 50498801739 remains failed; no child process, native library, compiler, Torch observer, or dtype test is rerun by this code.

## Invocation

Read receive-inputs.json. Its actual field is deliberately null. Only after collecting and immutably storing all four whole actual run/jobs/artifacts/job-log responses, set actual to an immutable map with keys run, jobs, artifacts, whole_log; every row is {blob_sha, bytes, sha256}. Call receiveDtypeChildActual(packet, readBlob, persistPart). readBlob returns the complete UTF-8 Git blob text. persistPart receives one canonical base64 UTF-8 part and exact original path/index/start/end/raw_identity/storage identity. It must create or reuse the complete immutable Git blob, read back the entire stored text, and return {blob_sha,bytes,sha256,complete_remote_UTF8_readback_verified:true}. A null actual map rejects before any read or write.

## Complete bytes and bounds

The original producer's inventory, every declared file, every 675,000-byte interval, empty files, all 16 KiB chunks, exact roles and global emission order are checked. The unchanged codec checks base64, complete DEFLATE, zlib EOF and Adler32; the old chunk receiver checks compressed/raw SHA256. A streaming SHA256 checks each whole file across all parts. Binary bytes are stored in canonical base64 and are never decoded as text during intake. Each part is at most 900,000 stored characters. All original limits remain: 256 files, 256 MiB for the original manifest, 64 MiB for other exported whole files, 384 MiB aggregate raw including inventory, and 4 MiB aggregate encoded including inventory. Original selected files additionally retain their 16 MiB/member and 64 MiB aggregate gates.

The host keeps metadata and immutable part locators instead of retaining every expanded file. Semantic review rereads the complete durable part blobs. Its evidence includes full before/after original official objects, current receiver source/physical identities, complete selected-member array and file hashes, full original application records and traceback, and all six original completed_owner first-clause values recomputed from the actual record. Valid UTF-8 child output is retained in full; otherwise its complete binary part locators and identities remain available. Missing original process files remain explicitly absent.

## Qualification boundaries

This is a read-only original-failure receipt. The host does not independently download or decode the 1,476,356,046-byte original ZIP or its TAR; those are claims from the fully received fixed CI verifier. The complete original manifest bytes are retained, but this semantic pass does not reparse all 43,838 manifest rows or independently hash the nonselected bodies behind the 165 inherited source-pin claims. A receiving failure remains a receiving failure even if it exported complete partial evidence. No green workflow alone upgrades the failed public dtype qualification.

## Source evidence

The source reviewer performs 103 finite source/interface checks. Separate bounded synthetic controls cover an empty file, non-UTF-8 binary bytes, a 675,003-byte two-part boundary, complete durable-part reread, and six missing/duplicate/role/interleaving/unlisted/census refusals. Their storage is explicitly an in-memory fixture, not an actual Git or process receipt. No original child bytes have been received at source-preparation time. Complete unexecuted draft corrections are retained with full forward/inverse substitutions.
