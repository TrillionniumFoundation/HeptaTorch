# Opt-in native integral last-axis product with keepdim

This stacks on exact [#112](https://github.com/TrillionniumFoundation/HeptaTorch/pull/112)
head `d484ac6117e19556ef488fb175ec10c9ef088c8c`. Wire command 3,
operation 26 implements CPU Bool/I64 `aten::prod.dim_int(x, -1, True)`
with implicit I64 output. For rank 1 to 4, the selected last axis is
replaced by a dimension of extent one. Rank-zero inputs still return
a scalar. Empty reduction rows return one, and empty output tensors
preserve the eager stride convention. All multiplication shares the
existing native row kernel and wraps at 64 bits. Output ownership is
independent. Op 25 retains keepdim=False.

This is a source-pinned opt-in, not a default runtime change, arbitrary
axis support, explicit dtype/out variants, AD, accelerator qualification,
or a whole-PyTorch acceptance claim.

## Reproduce

Follow the setup instructions in [#112's checked-in README](../opt_in_integral_prod_last/README.md)
to build the exact extrema and last-axis parent images and obtain the
locked ABI3 compiler/linker, CPython/CPU PyTorch 2.15.0+cpu environment,
and its installation report. Use a new scratch directory outside the
checkout. Then run:

```sh
set -eu
R=tools/current_runtime
D=$R/opt_in_integral_prod_keepdim
python3 -I -B "$D/prepare.py" --parent-source "$LAST_AXIS_SOURCE" --output "$SCRATCH/source-a"
python3 -I -B "$R/build.py" --manifest "$SCRATCH/source-a/manifest.json" \
  --source-root "$SCRATCH/source-a" --compiler "$COMPILER" --linker "$LINKER" --output "$SCRATCH/build-a"
python3 -I -B "$D/prepare.py" --parent-source "$LAST_AXIS_SOURCE" --output "$SCRATCH/source-b" \
  --expected-build "$SCRATCH/build-a/build.json"
python3 -I -B "$R/build.py" --manifest "$SCRATCH/source-b/manifest.json" \
  --source-root "$SCRATCH/source-b" --compiler "$COMPILER" --linker "$LINKER" --output "$SCRATCH/build-b"
cmp "$SCRATCH/build-a/heptatorch" "$SCRATCH/build-b/heptatorch"
for round in a b; do
  "$HEPTA_TORCH_PYTHON" -I -B "$D/qualify.py" --repository "$PWD" \
    --candidate "$SCRATCH/build-$round/heptatorch" --parent "$LAST_AXIS_ELF" --extrema "$EXTREMA_ELF" \
    --install-report "$HEPTA_PYTORCH_INSTALL_REPORT" --output "$SCRATCH/qualification-$round"
done
cmp "$SCRATCH/qualification-a/qualification.json" "$SCRATCH/qualification-b/qualification.json"
cmp "$SCRATCH/qualification-a/qualification.json" "$D/qualification.json"
```

Dot's two independent 15-object cold builds yielded identical image bytes
and qualification reports. The strict oracle verified 143 new cases
(27 views, 16 empty outputs, 11 identity-output cases), 419 exact output
words, complete input-storage readback, release-safe output ownership,
and all 143 exact-parent refusals. Each image reproduced the original
131-case last-axis result and transport fields exactly. An additional
local pass of the original #112 verifier reproduced its complete receipt
(including 108 extrema and 119 whole-product cases) after normalization
of the candidate digest and candidate-dependent nested receipt digest
only.
