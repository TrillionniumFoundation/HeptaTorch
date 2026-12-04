# Native abs on a common spatial and axis-product image

This opt-in image adds historical #118's exact native F32/F64 abs word
functions to the 813-function spatial/AD+axis source from #121. Unary 3/26
selects abs only for the supported floating types. Integral keepdim uses
opcode 130, as on #122; the old product 3/26 is still refused for integers.
Both abs wrappers retain all old rounding and frac dispatch. The spatial
AD, convolution and axis command implementations are unchanged.

Use the [#121 procedure](../unified-spatial-20261204/README.md) and
[common build procedure](../../tools/current_runtime/unified_cpu/README.md)
to reproduce the exact 813-function source and all three original spatial
ELFs. Run the following for the matched no-abs control and each cold abs
build. Choose `preserve` for Dot's locked F64 trunc reference profile; the
projection requires an explicit selection and does not infer it at runtime.

```sh
R=tools/current_runtime
U=$R/unified_cpu
python3 -I -B "$U/project_spatial_abs.py" --source "$EXACT_813_SOURCE" \
  --f64-trunc-snan preserve --output "$P/abs.hepta"
# Also create a matched control with --no-abs and a different output.
python3 -I -B "$R/partition.py" --runtime "$P/abs.hepta" \
  --name spatial-axis-abs --prefix spatialabs --output "$P/source"
python3 -I -B "$R/build.py" --manifest "$P/source/manifest.json" --source-root "$P/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$P/build"
"$TORCH_PY" -I -B "$U/qualify_spatial_abs.py" --repository "$PWD" \
  --source "$EXACT_813_SOURCE" --parent-build "$NO_ABS_BUILD" \
  --candidate-build "$P/build" --output "$P/abs-check" --f64-trunc-snan preserve
"$TORCH_PY" -I -B "$U/qualify.py" --repository "$PWD" \
  --build "$P/build" --output "$P/common-check" --square-autograd
```

The original abs differential runs unchanged except for exact executable
identity binding. The spatial replay uses the existing receipt-relocation
adapter with `MKL_CBWR=COMPATIBLE` in both oneDNN modes. The two repeated runs with MKL settings unset on
Dot also passed with identical numerical receipts, and all six slow-bias
discriminators reproduced the pre-bias result on this host. The original
#121 default-MKL failure on a different host remains: this is not a
portable default-reference claim. No #120 magnitude extension, general
backend coverage, or default runtime change is included.
