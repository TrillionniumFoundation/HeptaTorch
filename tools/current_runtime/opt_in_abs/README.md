# Opt-in native F32/F64 absolute value

Command 3/subop 26 computes the pinned AVX2 CPU Torch `aten::abs(Tensor)`
for no-gradient, contiguous zero-offset F32/F64 inputs (rank 0–4).
The native word function clears only the sign bit: negative zero becomes
positive zero, and NaN payloads and signaling bits are preserved. It reuses
the exact #114 typed allocation and contiguous traversal; no host numeric
implementation is added. This does not cover complex/integer/Half abs,
autograd, noncontiguous or positive-offset views, other devices, or default
runtime qualification.

## Reproduce

Prepare the exact #114 aggregate using the predecessor recipes starting from
the [frozen unary/copysign reconstruction](https://github.com/TrillionniumFoundation/HeptaTorch/pull/106)
and the #97 → #107 → #109 → #114 source preparation steps. Its aggregate
SHA-256 is `f9141f13db1761f48275632477f31975a33ded7e5266656dfc6081b089616c18`;
its cold binary SHA-256 is `782280331abbfd3904b2857371288aa4a0af8386ce71d54f3be50508bc3a34f5`.
Use the locked ABI3 compiler, entropy-capable session linker and official
Torch 2.15.0+cpu oracle with its fixed pip installation receipt.

```sh
R=tools/current_runtime
D=$R/opt_in_abs
for round in a b; do
  python3 -I -B "$D/prepare.py" --parent-source "$EXACT_114_SOURCE" \
    --output "$P/source-$round"
  python3 -I -B "$R/build.py" --manifest "$P/source-$round/manifest.json" \
    --source-root "$P/source-$round" --compiler "$COMPILER" --linker "$LINKER" \
    --output "$P/build-$round"
  "$HEPTA_TORCH_PYTHON" -I -B "$D/qualify.py" --repository "$PWD" \
    --parent "$EXACT_114_ELF" --candidate "$P/build-$round/heptatorch" \
    --output "$P/qualification-$round"
done
cmp "$P/build-a/heptatorch" "$P/build-b/heptatorch"
cmp "$P/qualification-a/qualification.json" "$P/qualification-b/qualification.json"
```

The test checks complete output words, layout and native physical ownership
before/after input release, original input readback, 978 old-source refusals,
four candidate out-of-scope refusals, and 28 unchanged trunc/floor/ceil/frac
response frames. Both terminal sessions passed the native ownership audit
and left no live public Tensor, Version, Hold, or Generator rows. The
retained backing inventories differ and are recorded rather than silently
counted as zero. See `evidence.json`.
