# Native F32 trunc, floor and ceil differentiation

Operations 19 (`trunc`), 20 (`floor`) and 21 (`ceil`) now participate in the
ordinary native F32 reverse graph. Private graph operation 53 contributes an
explicit positive zero through the existing owned gradient accumulator. It
materializes a previously absent input gradient and accumulates correctly into
an existing gradient. Incoming NaN and infinite seeds produce the same zero
derivative as the pinned PyTorch reference.

The HIA implementation propagates `requires_grad`, allocates the output,
retains its parent edge, traverses the reverse graph, accumulates gradients
and releases graph state. It does not save input or output values for this
derivative. Input/output mutation therefore does not create a saved-version
dependency. The existing numerical word kernels and no-grad results remain
unchanged. The shared function still refuses differentiation of operation 22
(`frac`), whose derivative requires a separate implementation.

## Source composition

`project.py` exports `project(parent_bytes)` and `verify(parent_bytes,
candidate_bytes)`. Four exact predecessor function bodies are pinned in
`source-contract.json`: `opt_in_round_f32`, `partial_apply_node`,
`gradient_direct` and `to_original_incoming_describe`. This permits composition
with independently checked additions that preserve those bodies. The
projection changes only those functions and appends
`opt_in_rounding_f32_backward`; its inverse restores the complete input bytes.

The executed parent is the common 854-function source combining floating
argument reductions, nearest-even round, round differentiation and strided
rounding. The rounding derivative successor contains 855 functions in 16
compilation units.

| Identity | SHA-256 |
| --- | --- |
| Executed parent source | `87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7` |
| Successor source | `f21567229b145c585a0c7b5481cdaa12aa3d82ca65bfaab9d1f6b37a3cbae94a` |
| Successor executable | `4e9fe21b0614604667cd378c066e1fbd8cfaf09b04cdf8bfc7345ec972f2749c` |

## Executed verification

Two cold builds reproduced all 16 native objects and the final executable.
The same executable passed 189 differentiation cases with 756 seeded backward
rounds, 189 no-grad cases, 75 graph compositions, nine input/output mutation
cases and three sets of admission/rollback controls. Shapes cover rank 0–4,
empty tensors, scalar and vector tails. Values and seeds include signed zero,
subnormals, infinity and several NaN payloads. The suite compares actual Torch
outputs and gradients, physical native storage, shape/stride metadata,
independent Storage/Version identities and unchanged inputs.

Graph compositions cover both orders of square and rounding, nearest-even
round followed by each operation, and both orders of a square/rounding fanout.
Public intermediate handles are released before backward. Clearing gradients
and materializing them again is exercised for every differentiation case.
Each operation also reaches a real native allocation shortage, verifies full
owner rollback, restores the exact original address-space limit, repeats the
identical failed request successfully and runs backward on the recovered
result with NaN seeds. All terminal owner audits are empty.

The main execution records 11,775 protocol frames and all eleven original
locked-oracle provenance checks pass. The separate `retain.py` runner checks
retained nonleaf gradients, repeated backward, gradient replacement, empty
gradients and backward after public input release. Its original and final
outcomes are retained with the build and main execution artifacts.

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/opt_in_rounding_autograd/project.py \
  --parent-source "$PARENT854/aggregate.hepta" --output "$ROUNDING_AD"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$ROUNDING_AD/source/manifest.json" --source-root "$ROUNDING_AD/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$ROUNDING_AD/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/opt_in_rounding_autograd/qualify.py \
  --repository "$PWD" --build "$ROUNDING_AD/native" \
  --parent-build "$PARENT854/native" --parent-source "$PARENT854/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$ROUNDING_REVIEW"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/opt_in_rounding_autograd/retain.py \
  --repository "$PWD" --build "$ROUNDING_AD/native" \
  --parent-source "$PARENT854/aggregate.hepta" --install-report "$INSTALL_REPORT" \
  --output "$ROUNDING_RETAINED_REVIEW"
```

This derivative currently retains its predecessor's contiguous, zero-offset
F32 layout profile. Other floating dtypes, general strided inputs, higher
derivatives, out/in-place variants and complete PyTorch declaration acceptance
remain separate work. The full target ledger receives no closure credit from
these finite CPU cases.
