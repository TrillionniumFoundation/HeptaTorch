# Explicit F32 Conv2d with smaller normal operands

This opt-in successor to [#115](https://github.com/TrillionniumFoundation/HeptaTorch/pull/115) changes one immediate in the HIA magnitude guard for wire opcode 128. Signed zeros and normal operands of magnitude `[2^-32, 8]` are admitted instead of `[2^-24, 8]`. The fused tap order, bias modes, geometry, no-gradient restriction, fresh output and automatic-op127 refusal remain unchanged. Nonfinite, subnormal and other out-of-range operands still refuse.

Within this interval every nonzero F32 multiplicand is a multiple of `2^-55`; its exact product is a multiple of `2^-110`. The bias, all exact intermediate sums and their rounded F32 values remain on that lattice, starting at zero or bias, and the 18 products plus bias cannot overflow. Thus this expansion does not require a subnormal intermediate. This is an arithmetic bound on the inputs, not a general PyTorch implementation claim.

Two cold builds matched all 15 objects and the final ELF. For each of the two explicitly selected oneDNN implementations (uncapped jit:avx512_core and capped jit:avx2), the live tests matched 76 added cases / 1,520 words and all 90 previous cases / 1,800 words. Exact #115 refused all added cases without mutating owners. The unchanged path comparisons, physical input/output ownership checks, configuration refusals and exact bit comparison use the inherited native wire consumer. The default runtime is unchanged.

## Reproduce

Generate `fma.hepta` and build the exact #115 executable using the [parent recipe](../opt_in_conv2d_cpu_fma/README.md). Then generate the two fresh candidate builds:

```sh
c=tools/current_runtime
q=$c/opt_in_conv2d_fma_small_normal
python3 -B "$q/project.py" --parent "$w/fma.hepta" --output "$w/small.hepta"
for n in 1 2; do
  python3 -B "$c/partition.py" --runtime "$w/small.hepta" --name conv-fma-small-normal \
    --prefix smallfma --output "$w/small-source-$n"
  python3 -I -S -B "$c/build.py" --manifest "$w/small-source-$n/manifest.json" \
    --source-root "$w/small-source-$n" --compiler "$HEPTA_STACK_BUILD/stack-module-compiler" \
    --linker "$HEPTA_STACK_BUILD/stack-linker-session" --output "$w/small-build-$n"
  for m in 0 1; do
    (
      unset ONEDNN_MAX_CPU_ISA DNNL_MAX_CPU_ISA
      if [ "$m" = 1 ]; then export ONEDNN_MAX_CPU_ISA=AVX2; fi
      ATEN_CPU_CAPABILITY=avx2 "$HEPTA_TORCH_PYTHON" -s -E -B "$q/qualify.py" \
        --binary "$w/small-build-$n/heptatorch" --before "$w/fma/heptatorch" \
        --source "$w/small.hepta" --wheel "$PINNED_TORCH_WHEEL" \
        --install "$PINNED_TORCH_INSTALL_REPORT" --mode "$m" > "$w/small-report-$n-$m.json"
    )
  done
done
```

[Receipt](receipt.json) pins the scoped cold-build and differential outputs. It does not qualify the composed #117 spatial/AD branch, additional shapes, the automatic route, or the full PyTorch declaration.
