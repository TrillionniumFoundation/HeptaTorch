# Small-normal Conv2d FMA on the shared spatial/axis/abs image

This opt-in follow-up changes exactly one HIA immediate in
`conv_fma_gate_words`, reducing the nonzero normal-operand floor from
2^-24 to 2^-32 as in #120. It retains #123's abs and unary/axis routing,
spatial AD, old scratch-owner handling, and all other Conv2d gates.
In particular, opcode 127 still refuses the unsupported automatic
oneDNN route. The explicit opcode 128 remains scoped to the prior F32
shapes, batches and accumulation modes; this does not generalize Conv2d.

Reconstruct the matched #123 preserve-profile abs build using
[its exact recipe](../unified-spatial-abs/README.md). Set `P` to a new
directory and obtain the unchanged #120 verifier from
[the exact #120 checkout][120], with all of its sibling test helpers.
Build each independent candidate with the pinned tools:

```sh
R=tools/current_runtime
U=$R/unified_cpu
python3 -I -B "$U/project_spatial_small_fma.py" \
  --parent "$ABS_BUILD/runtime.hepta" --output "$P/runtime.hepta"
python3 -I -B "$R/partition.py" --runtime "$P/runtime.hepta" \
  --name spatial-axis-abs-fma --prefix spatialabs --output "$P/source"
python3 -I -B "$R/build.py" --manifest "$P/source/manifest.json" \
  --source-root "$P/source" --compiler "$COMPILER" --linker "$LINKER" --output "$P/build"
```

For each `MODE` (0 uncapped, 1 with `ONEDNN_MAX_CPU_ISA=AVX2`), run
with `ATEN_CPU_CAPABILITY=avx2`, first with MKL settings unset, then with
`MKL_CBWR=COMPATIBLE`. These are host-scoped results, not a portable claim
about default MKL dispatch.

```sh
"$TORCH_PY" -I -B "$U/qualify_spatial_small_fma.py" --repository "$PWD" \
  --original-small-qualifier "$EXACT_120/tools/current_runtime/opt_in_conv2d_fma_small_normal/qualify.py" \
  --parent-build "$ABS_BUILD" --build "$P/build" \
  --spatial-base "$SPATIAL_INPUTS/bias-first-build/heptatorch" \
  --wheel "$TORCH_WHEEL" --install-report "$TORCH_INSTALL_REPORT" \
  --output "$NEW_CHECK_OUTPUT" --mode "$MODE"
```

The unchanged #120 verifier replays both the original magnitude domain and
the extension. The nested historical spatial/AD verifier and original
mixed ownership pipelines are replayed against the same executable. The
old exact `0x337fffff` guard still refuses on the matched parent; it must
now succeed and match real Torch on the candidate. The report explicitly
separates this expected contract delta from regressions. No change to
the default runtime or full acceptance.

[120]: https://github.com/TrillionniumFoundation/HeptaTorch/tree/029d5f3cd4be69155a407323859da77c842dac76
