# Complete original short32 failure recovery

This isolated receiver reads the original failed run 50172778620, attempt 1, head b933045b02e93bc09a26dbc08f3cf6e552777d4a, job 154724932156. It does not execute an archived program, relink an object, retry a native case, or change a production source.

The fixed artifact is 17174181258: 4,219,507,126 ZIP bytes, SHA-256 81fa01dbef313444a5a35e33a5bc3053d9d9d16e79d6a4abbd153c031f107ee7. Its complete original TAR is 5,725,214,720 bytes, SHA-256 7ea6d736e1aafb2fdf15c335dcacd1a89bbc5f8f032068406a8fccf20c61d738, with 40,192 members. These identities came from complete official failed-run evidence; this new receiver has not yet downloaded that archive.

## Whole archive and actual failure

The old 38,994-byte companion receiver is retained in the source ledger in full. Six complete transformations derive the new receiver, with forward, global inverse, and recorded-position inverse checks. All unchanged archive, API, TAR, ZIP, mode, link, CRC, source, and lossless codec predicates remain in their complete original bodies. The only change to complete_archive adds explicit optional exact member selection. Their presence is reported from the full manifest; absence is never replaced by a fabricated report.

The ZIP remains outside the uploaded preparation directory. The original TAR is streamed directly from its ZIP member, without another 5.73 GB TAR copy. Every regular member is read through EOF and hashed; all headers, links, permissions, original timestamps, ZIP CRCs, checksum lines, native receipt fields, and whole TAR extent are checked.

The receiver retains the complete original manifest and all selected original bytes, including:

- both complete run output streams and all relink child output/receipt bytes;
- the full failed coordinator, successful receiving report, source preflight, before/after source receipts, and incomplete experiment custody;
- the unchanged 11,962,817-byte original 45-object request and complete original failed build report;
- every fixed archived source and any actually present relink request, report, stdout, or stderr.

All 449 original source receipts remain full seven-field historical physical records. Their original and readonly snapshot identities/modes/timestamps are checked against the fully read TAR. Current receiver inode values are never substituted for those historical values. The exact original 17 expected report names and five missing-success reports remain explicit.

Critical original stderr/stdout/runner streams are exported immediately after whole archive authentication, before subsequent diagnostic assertions. Each full stream uses the unchanged 16,384-character zlib/base64 codec, with chunk SHA, full uncompressed/compressed SHA, EOF, roundtrip, role and member. Each merged encoded stream is limited to 2 MiB. Saved coordinator traceback and uncaught stderr are independently retained in full: the outer main() frame makes a raw substring assertion inappropriate. No exception class or root cause is guessed.

## Complete selected-byte transport

After successful strict recovery, every retained file is concatenated into one exact byte payload. A full manifest gives each file and each 1 MiB interval its offset, size and SHA. The 256 MiB payload bound and 256-part maximum are admission limits, not observations of this unexecuted receiver.

Each part job authenticates the successful preparation job, all its actual step fields, and the exact same-run artifact metadata. It reads every preparation ZIP file through EOF/CRC and checks the whole payload and every embedded file interval before exporting its selected part. Full metadata is saved before and after; preparation job and artifact identity must remain unchanged. The enclosing workflow may still be queued, in progress, or completed while its matrix is scheduled; that whole observed status is retained, while the preparation job itself must already be completed and successful. No partial digest, cached admission proof, JSON reserialization, or selected-only ZIP read replaces complete verification.

Raw original JSON is transported as bytes. Python parsing is used for semantic checks, but the saved original bytes, unsafe integer tokens, all whitespace, streams, and payload are kept unchanged.

## Execution interface

Source-only:

    python3.12 -I -S -B tools/explicit2492_short32_failure_recovery_v1/recover.py --check-only --output FRESH_DIRECTORY

Authenticated whole original preparation:

    python3.12 -I -S -B tools/explicit2492_short32_failure_recovery_v1/recover.py --output FRESH_PREPARATION_DIRECTORY --zip FRESH_EXTERNAL_ZIP

The part CLI takes the exact preparation run/attempt/head, artifact ID/size/SHA, plan size/SHA, one canonical index, a fresh output directory, and a separate fresh ZIP path. The workflow supplies these fields from authenticated actual metadata and successful preparation outputs.

The two-job workflow preserves the original Ubuntu runner, complete checkout action, 60-minute archive-read budget, upload action, 30-day retention, and compression level. It adds explicit source admission, upload retry/finalization, and bounded part jobs. It never runs a compiler, native program, Torch, or an old numeric suite.

## Qualification boundary

Current delivery is source only. Actual Python execution, full archive reception, payload sizes, and the relink root cause remain pending Actions. The original short32 failure remains failure, the new application remains unqualified, and public qualification remains HOLD. Any production repair follows receipt of the exact original traceback and retained inputs.
