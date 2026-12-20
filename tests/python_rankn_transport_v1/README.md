# Native Python rank-N Tensor transport

The public Python client now constructs and inspects rank-0 through rank-64 F32, F64, int64 and bool tensors through the HIA process. This increment covers native literal/byte construction, metadata, exact byte reads, nested return formatting, explicit nonnegative-stride aliases, transpose, release, and tracked floating cumsum/cumprod with native gradient tensors. Python formats geometry and packets; tensor arithmetic, differentiation, Storage lifetime and atomic rollback execute in HIA.

## Actual current-image validation

The exact 13,639,680-byte image `c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf` passes all 26 rank-N cases and all 21 predecessor client cases. There are 48 cleanly closed native processes and 719 complete request/response pairs, independently read back in full. The [complete cold-build record](../../tools/current_runtime/scan3924_tracked_leaf_v4/evidence/primary-complete-paired-v1/) binds the new dense tracked-F64 descriptor repair to the full HIA source and both cold builds.

The 26 cases cover rank5/rank6/rank64 for all four dtypes, empty tensors, four tracked floating scans and their gradients, aliases surviving base release, nonzero offsets, typed transpose, nested input, a 4 MiB zero-stride F64 read, a 2 MiB F32 read whose final dimension exceeds one response, exact signed-zero/subnormal/NaN/full-width-int64 words, and five caller refusals before any wire request. The 21 original client case functions retain their bodies except the old rank5-refusal example, which explicitly becomes a rank65 refusal. The seven other caller controls remain unchanged; the complete source inverse records the native pin and import-path adaptations. Original physical qualification is not transferred.

The archive preserves all 801 records and 32,916,417 original bytes, including the earlier native refusals, first 18/24 client failure, corrected 24/24 probe, initial 20/21 compatibility run, and final 47-case run. The earlier client failures exposed two transport mistakes: taking the trailing requires-grad command result as the new handle, and budgeting a three-row chunk response as one row. Both are fixed in the published source. Every archive member, mode, gzip CRC/EOF and current frame has been independently verified; restored copies are new physical files.

## Run against the new native image

From the repository root, replace the binary path with your freshly built image:

```sh
python3 -I -S -B tests/python_rankn_transport_v1/run.py \
  --binary /path/to/heptatorch \
  --sha256 c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf \
  --output build/python-rankn26
python3 -I -S -B tests/python_rankn_transport_v1/legacy.py \
  --binary /path/to/heptatorch \
  --sha256 c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf \
  --output build/python-legacy21
```

Each output directory must be new. The runners select `bindings/python` from this checkout by default and accept explicit `--bindings` for an isolated source checkout. They preserve every native frame and terminal record.

To restore all original evidence without executing archived code:

```sh
python3 -I -S -B tests/python_rankn_transport_v1/restore.py \
  --index-sha256 a68e22de29cae53d2371d736d94ce9398d6b09e1877ea76b398e00394833aeaa \
  --output build/python-rankn-originals
```

## Current boundaries

Literal requests still obey the original one-MiB frame limit, shape dimensions remain bounded by 262,144, and tensors by 16,777,216 elements. Full logical reads are split into bounded atomic native alias/read/release frames. Explicit-shape `view` retains its rank-at-most-four route. Other Tensor methods retain their existing native-operation coverage. This finite client result does not close complete Python/C++ PyTorch API compatibility, wheel/platform packaging or the repository's full rewrite gates.
