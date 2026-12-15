# Complete byte readback for an explicit immutable Git commit

This transport reader accepts a fixed JSON array of exactly `path`, `source`, `bytes`, `sha256`, and `git_blob_sha1`. It reads every original source file before and after, checks its complete physical identity and bytes, and executes the complete original HTTP range-fetch function without any body edit. Each response retains its request, headers, status, exact range, EOF and complete response body. Complete downloaded objects must match both hashes and every source byte. Empty files still require an actual successful HTTP request.

The wrapper's whole source SHA256 is `8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b`. Its sibling frozen reader is 12,478 bytes with SHA256 `270ea10b655c62324e91b645469a88c20e3403d53ffcb458a80a3cc92604a9f3`; the unchanged nested fetch function has SHA256 `890b988e0e2ce93da2a7e33c9c70275a363c7ad788a52e0455778623a18bbfa8`.

The independent generic invocation completed with authoritative exit 0 and both durable EOFs on one complete 6,291,456-byte original archive fragment: 12 HTTP 206 intervals, full SHA256 `66fc73d60d3de5bd2f87f54e45e1db2e2f717d8f1b485327499d98142cb7c521`, Git blob `fd93cf5ce57935d9789326f486aee8634b026429`. The report and complete before/after identities are in `reports/exact_http_range_readback_v2/actual-blob316-20261215`. This is one-object transport qualification; full F64 archive publication and decode remain separate requirements.

The initial wrapper's missing whitespace caused a real Python syntax failure. Its source and authoritative failure are retained. V2 restores the entire failed wrapper by reverting that one whitespace change. The original fetch implementation was never modified.

```sh
python3.12 -I -S -B http_ranges.py \\
  --manifest manifest.json --expected-manifest-sha256 MANIFEST_SHA256 \\
  --expected-count N \\
  --expected-source-sha256 8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b \\
  --commit IMMUTABLE_COMMIT --prefix REPOSITORY_PATH_PREFIX \\
  --output NEW_OUTPUT_DIRECTORY --workers 1
```

The output directory must not exist; its parent must exist. The budget covers the selected full files, response bodies and an explicit reserve. The reader never changes a Git ref, runs Torch or native kernels, or reclassifies an earlier failed transfer.
