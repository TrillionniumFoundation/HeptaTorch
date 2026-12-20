# Two default-clone preserve-format checks

Both specified F32 and F64 cases pass on native image 7cf5f7b0. A tracked contiguous 2×3 input is transposed to shape (3, 2), strides (1, 3), then cloned through the unchanged public opcode18 wrapper. The clone keeps those strides, has distinct nonzero storage and version identities, and preserves the logical values [1, 4, 2, 5, 3, 6].

Backward uses seed [2, 3, 5, 7, 11, 13]. The base gradient is [2, 5, 11, 3, 7, 13], the exact inverse permutation. The seed and all forward values remain unchanged; both audits succeed.

These two cases produced 42 checks and 72 complete frames across two clean native exits. The outer process exited 0 in 0.367450571 seconds, reached both EOFs, and produced no stderr. No HIA or binding implementation was changed. This finite result does not imply support for every clone layout or memory-format keyword.

## Reference

The [official torch.clone documentation](https://docs.pytorch.org/docs/2.16/generated/torch.clone.html) specifies preserve_format by default, retaining strides for dense nonoverlapping strided input, and describes clone as differentiable. The transpose covers offsets (0, 3, 1, 4, 2, 5), which are exactly 0 through 5 without repetitions or holes. Expected values and gradients were derived from this permutation; Torch was not executed.

## Complete recorded evidence

~~~sh
python3 -I -S -B tools/current_runtime/clone_preserve_format_review_v1/verify.py \
  --output /absolute/new/recovery-directory
~~~

The reader restores and checks all 30 original files, all byte and mode identities, both complete raw streams and terminals, and all saved layout/value/gradient observations. It is data-only and does not start a native process. The archive includes the exact original runner and frozen bindings.

The native image is an external input from the separately published mean implementation. Its exact SHA is recorded in archive-index.json. Global owner, source33 and default-runtime qualification remain unchanged.

A repeatable native runner with only argument handling added is included as run.py. Its run_case body is byte-identical to the executed original:

~~~sh
python3 -I -S -B tools/current_runtime/clone_preserve_format_review_v1/run.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae \
  --output /absolute/new/actual-directory
~~~

The configurable runner itself has not been rerun for this publication; the archive preserves the original executed source and its complete actual results. The separate mean review is archived at commit 2f48e85b8eb48ecdb77937f283873160fa2ae3db; its results are not substituted for these two clone runs.
