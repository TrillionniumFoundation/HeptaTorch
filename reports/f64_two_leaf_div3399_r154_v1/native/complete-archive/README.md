# Complete original div48 archive

This package restores the existing successful F64 two-leaf division run. It does not execute HeptaTorch or PyTorch.

## Bound implementation and actual execution

- Source: 11,141,987 bytes, SHA256 `41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c`.
- Native: 12,550,144 bytes, SHA256 `262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3`.
- Original native and full replay job: `1a2894bef9f-774e-5685`, authoritative succeeded / exit 0, complete durable stdout and stderr.
- Original read-only archive job: `1a28954d8f9-774e-5706`, authoritative succeeded / exit 0.
- The 48 cases are the frozen literal projection from the original binary fixture. Their data, shapes, strides, seeds, mutations, retention actions, lifetime checks and numeric tolerances were retained. Only the operation-specific fixture labels and division classifications changed, with complete source inverses retained in the execution package.
- The implementation domain is F64, same shape, both inputs requiring gradients, direct leaf inputs, rank at most 4, and at most 256 elements. This package does not claim unsupported broadcast or other graph domains.

## Actual complete recovery

The frozen Python reader completed with exit 0. It read all 138 original archive chunks and all three original manifest chunks, verified exact gzip CRC and EOF, and restored every original file and mode.

All 4,056 files (135,411,687 bytes), 1,071 complete Owner files (696,227,184 bytes after decompression), and 96 independent case reports match the original manifest and aggregate reports. Both complete reports retain 48 passing cases, 144 events, 126 backward attempts, 114 successful backward calls, 12 genuine Saved/freed errors, 12 mutations, 8,769 frames and 24,291 Owner reads. Every input and restored output was read again.

JSON integers use Python integers and floating values use Decimal. Original duplicate-key, non-finite, archive path, file-mode, Owner decompression, checksum, EOF, census and process-exclusion predicates remain unchanged. The tar decompression bound remains the original 192 MiB. The reader's complete inverse to the successful prior reader is published alongside its source.

The local materialization of the three original manifest responses initially added one final newline. The guard rejected those copies before archive restoration. The exact original Git bytes were restored, and the initial guard failure, original added-newline copies, correction code, complete correction result and successful reread are retained under `local-materialization/`. Original Git objects and original H files were never changed. Eighteen intermittent read errors are retained under `execution/`; only missing chunks of the same immutable files were read again.

## Reproduction and scope

`index.json` and `config.json` contain complete paths, byte lengths, SHA256 values and Git blob identities. Materialize the indexed package files at the absolute input root recorded in the frozen configuration. Run the exact isolated-Python command in `restore-request.json` with a fresh output directory. The original executed output is preserved in `execution/completion.json`.

This reader establishes complete archival byte equality and the original report comparisons. An independent physical Owner decoder is a separate check; its result is not replaced by this reader. Existing complete fixed-reference and custody archives are reused by their full identities, without rerunning Torch or claiming a new installation scan. No other image or test population is qualified by this package. It does not change the default runtime or establish completion of the full PyTorch rewrite.
