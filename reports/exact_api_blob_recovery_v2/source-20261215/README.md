# Exact GitHub object API recovery

This transport helper accepts a JSON array of exact `{path,source,bytes,sha256,git_blob_sha1}` items and a whole-manifest SHA/count. For each item it makes a real GET. A present object is fully decoded and compared with the original bytes. Only an actual complete HTTP 404 response permits a POST; the accepted object is then read back through a second full GET. All request JSON, full response JSON, both process streams, EOF and exact-PID cleanup receipts are retained. Every source byte and producer is checked again at completion. It never changes a branch or claims numerical qualification.

Executed source `blobs.py`: 10,301 B / SHA256 `8062e4bb6f2823c130c5949dc30cf92d9675d8cc35a7819697671f28fce7a3e2`. The exact transport-only process helper is `3b6f96775be014792b3f4958e730a866c67eb02ee034d5daa3d963bfa5e1237a`: its two explicit inverse edits recover the complete original `36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523` supervisor. Native/reference supervisors are unchanged.

Source AST/compile and full supervisor inverse actually succeeded in job `1a27b50f90f-10ced-1e6df`, with 753 stdout bytes, no stderr, exit 0 and complete durable EOF. The earlier stage `1a27b506e38-10ced-1e6d3` failed on a missing space in `__debug__ and`; its exact attempted source and failed authority remain here. The corrected helper has not yet completed a blob-list execution in this checkpoint.

The previous F64 V5 Git upload attempt really failed with exit 1 in job `1a27b371fce-10ced-1e5ed`. Its 644 stderr bytes and complete authority remain failed; no numerical result or old failed upload is relabelled.

CLI:

```sh
python3.12 -I -S -B tools/evidence/exact_api_blob_recovery_v2/blobs.py \
  --manifest /absolute/items.json --expected-manifest-sha256 FULL_SHA256 \
  --expected-count EXACT_COUNT \
  --expected-source-sha256 8062e4bb6f2823c130c5949dc30cf92d9675d8cc35a7819697671f28fce7a3e2 \
  --output /absolute/new-output --workers 4 --reserve-free-bytes 8589934592
```

A plan object containing a `files` member must first be projected into its exact array in a separate file; the new file's hash must be supplied. The original plan and any previous failed attempts remain untouched. The helper verifies an explicit blob list. Publishing a complete tree, branch lease, whole archived corpus and original numerical qualification are separate subsequent obligations.
