# F32 round reverse differentiation

This native extension connects operation27 (`round`, decimal places zero) to
the ordinary F32 reverse graph. A new private graph operation52 contributes
positive zero for every input element. It retains the input graph edge, creates
an actual gradient when the leaf previously had `grad=None`, and accumulates
into an existing gradient through the original native gradient machinery.

The derivative does not read either the input value or incoming seed value.
Consequently a NaN or infinite seed still produces zero, and ordinary no-grad
mutation of the input or output does not invent a saved-version dependency.
The original round word kernels remain byte-identical. All allocation, graph
recording, traversal, accumulation and release execute in HIA.

The projector requires the exact851-function round parent and changes only
`opt_in_round_rne`, `partial_apply_node`, `gradient_direct` and
`to_original_incoming_describe`; it appends `opt_in_round_f32_backward`.
Reversing these changes restores every parent byte. The `typed_descriptor`
allocation flag remains enabled for both differentiable and ordinary outputs.

## Executed verification

Two cold builds of the852-function,16-unit candidate reproduced all object
hashes and ELF SHA-256
`9ea78faffed3db2d6ca3e897ad1f5ceedc1c075ca0c444433da0f9c9ef08527f`.
Source SHA-256 is
`da47363c15cad1f4437fe4774cb09cbcc3882a48d49dcb877688b5e9f071bb9b`.
The unchanged locked PyTorch2.15.0 CPU oracle passed its eleven provenance checks.
The same native image executed:

- All120 original no-grad round cases and194,602 exact output words, including
  every F16 and BF16 encoding.
- Sixty-three F32 differentiation cases with252 seeded backward rounds,
  repeated accumulation, empty tensors, rank0–4, gradient clearing and
  rematerialization, signed zeros, subnormals, infinities and NaN payloads.
- Twenty-five square/round, round/square, repeated-round and two-sided fanout
  graph compositions after the public intermediate handles were released.
- Input, output and combined mutation; the original parent rejection of a
  differentiable input; invalid/stale handles and complete failed-frame rollback.
- A real native address-space allocation failure, complete owner rollback,
  restoration of the exact previous OS limit, successful repetition of the
  identical frame and successful backward through the recovered result.

The completed run contains3,804 native protocol frames. Terminal physical
owner audits find no live Tensor, Version, Saved or gradient Hold objects.
Full raw evidence, the first incorrect allocation-flag attempt and the original
public-handle-versus-descriptor-ordinal test failure are retained in
`validation/round-autograd-20261204`.

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/opt_in_round_autograd/project.py \
  --parent-source "$ROUND851/aggregate.hepta" --output "$ROUND_AD"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$ROUND_AD/source/manifest.json" --source-root "$ROUND_AD/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$ROUND_AD/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/opt_in_round_autograd/qualify.py \
  --repository "$PWD" --build "$ROUND_AD/native" \
  --parent-build "$ROUND851/native" --parent-source "$ROUND851/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$ROUND_AD_QUALIFICATION"
```

This component adds first-order F32 differentiation to the parent's canonical
row-major layout profile. General strided round is a separate source transition
that must be composed and executed explicitly. Other floating differentiation
dtypes, higher-order derivatives, decimal arguments, out/in-place APIs and
whole-declaration acceptance remain open work.
