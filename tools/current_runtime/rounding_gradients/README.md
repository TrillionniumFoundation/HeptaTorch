# Native F32 floor, ceil and trunc gradients

The native F32 `trunc`, `floor` and `ceil` operations now participate in the
ordinary reverse graph. Wire command3 operations19,20,21 retain their existing
exact forward kernels and create an owned graph edge when their input requires
a gradient. The edge uses the established operation52 zero-derivative kernel:
each input element receives positive zero through the ordinary gradient
accumulator. Existing gradients are accumulated, absent gradients are
materialized, and gradient clearing and rematerialization preserve the same
ownership rules as other native reverse operations.

The derivative reads neither input values nor incoming seed values. NaN and
infinite seeds consequently produce zero without evaluating `seed * 0`.
Input and output mutation do not create a saved-value dependency. The graph
retains its input after the public intermediate handle is released.

## Composition and source identities

`parent.py` reproduces common854 from the published common853 round/arg-axis
source and the round852 reverse edge. It checks both complete historical
component identities, every changed function, and an exact inverse to
common853. It does not read mutable development directories.

`project.py` changes only `opt_in_round_f32`. It admits F32 gradients for
operations19–21, propagates the input gradient flag into the output allocation,
and records operation52. The shared loop still refuses gradients for `frac`
and `abs`, whose wire operations are22 and26 in the common runtime. All word
kernels and all reverse-graph helpers remain byte-identical to common854.

| Item | SHA-256 |
| --- | --- |
| Common854 source | `f5ef75009dc6d83b5af5166315e6bebdf6badd9ab902eb9cfc3bc8ed55090a52` |
| Common854 executable | `efe6ac6e4799ca6eda01da90ee38c28f04c4aa9b6dbbe0e9b7a770dedccc2937` |
| Rounding-gradient source | `4b8d2adbee599df87c9b84842079e094dac9988741fd4832c672da91e0b0c422` |
| Rounding-gradient executable | `8a056a785ffc8efed3794e0285090f49fba248383da90b593196e207e2643554` |

Two cold builds reproduced all16 native objects and the complete executable.
The candidate retains854 core functions in16 compilation units. Allocation,
forward arithmetic, graph traversal, accumulation and release execute in HIA.

## Executed comparisons

The locked PyTorch2.15.0 CPU reference passed all eleven original provenance
checks, with AVX2 and one reference thread. The native candidate completed:

- All927 original F32 rounding forward cases, covering48,840 exact words.
  Every case also ran on the common854 parent. The matrix includes signed
  zeros, subnormals, all relevant exponent boundaries, signaling and quiet NaN
  payloads, scalar tensors, empty dimensions, vector tails and ranks0–4.
- 189 differentiation cases and756 seeded backward rounds, including NaN,
  infinity, signed-zero and subnormal seeds, repeated accumulation, explicit
  gradient clearing and rematerialization.
- 90 compositions with square, nearest-even round, both orders of fanout, and
  preexisting nonzero gradients. Public intermediate handles are released
  before reverse traversal.
- Nine input/output mutation cases, original parent gradient refusals,
  invalid-suffix rollback, stale-handle errors and retained Bool refusals.
- Three actual address-space allocation failures, one per operation. The
  complete owner state remains unchanged on failure; restoring the previous
  limit permits the identical request and a subsequent backward pass.

The successful run contains23,758 native protocol frames. Terminal ownership
audits check that Tensor, Version, Saved and gradient Hold objects are released.
The reference archive retains actual eager input, result and gradient buffers,
alongside raw native request/response streams, physical owner snapshots,
process exits and both-stream EOF receipts.

The first qualifier run used the historical component's operation23 for an
`abs` refusal control. The common runtime uses26, so that attempt observed
unknown-operation status4 and failed the test's incorrect expected status5.
Its original source, failure and raw transcripts are preserved. The full
successful rerun uses the actual common operation26. No native source changed
between those attempts.

## Reproduction

Use the fixed HIA compiler, session linker and official Torch environment from
`docs/current-runtime.md`. `PARENT848` must be the exact preserving-profile848
aggregate source. Every output directory below must be new.

```sh
python3 -I -S -B tools/current_runtime/rounding_gradients/parent.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$WORK/common854"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/common854/source/manifest.json" \
  --source-root "$WORK/common854/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$WORK/common854/native"
python3 -I -S -B tools/current_runtime/rounding_gradients/project.py \
  --parent-source "$WORK/common854/aggregate.hepta" --output "$WORK/candidate-a"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/candidate-a/source/manifest.json" \
  --source-root "$WORK/candidate-a/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$WORK/candidate-a/native"
python3 -I -S -B tools/current_runtime/rounding_gradients/project.py \
  --parent-source "$WORK/common854/aggregate.hepta" --output "$WORK/candidate-b" \
  --expected-build "$WORK/candidate-a/native/build.json"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/candidate-b/source/manifest.json" \
  --source-root "$WORK/candidate-b/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$WORK/candidate-b/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/rounding_gradients/qualify.py \
  --repository "$PWD" --build "$WORK/candidate-a/native" \
  --parent-build "$WORK/common854/native" \
  --parent-source "$WORK/common854/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$WORK/qualification"
```

The existing layout profile remains zero-offset contiguous F32, ranks0–4.
General strided inputs, other differentiable dtypes, higher-order AD and
out/in-place variants remain separate implementation work. These executed
cases do not alter complete declaration or subsystem acceptance counts.

The callable `qualify` entry accepts an explicit source-verification object.
A composed runtime must supply a verifier that reproduces its entire source
and verifies this exact native transition before the unchanged numerical,
ownership and resource cases execute. The standalone CLI always requires the
exact source above.
