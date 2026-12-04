# Native typed sign and F32 reverse differentiation

Unary operation18 now implements `torch.sign` for the six public tensor types:
F32, Bool, I64, F64, F16 and BF16. The HIA kernel reads IEEE encodings directly,
returns positive zero for either signed zero or NaN, and returns the signed
unit value for every other floating encoding. Integer signs include INT64_MIN;
Bool results retain Bool dtype. No host numerical routine executes the operation.

The output owns independent Tensor, Storage and Version objects. The existing
pointwise layout planner preserves dense permutations and selects the same
output order as the locked Torch reference for overlapping, zero-stride,
offset, scalar and empty inputs. The Half constructor currently exposes dense
tensors directly and strided layouts through F32 view plus preserve-format cast;
the qualifier exercises both actual routes.

F32 inputs participate in ordinary first-order reverse differentiation through
the shared operation52 zero-gradient edge. Gradients materialize and accumulate
through the existing native gradient machinery. The edge saves no input/output
values, so input/output mutation does not introduce a saved-version dependency.
Nonfinite incoming seeds produce positive zero. Public intermediate handles may
be released before backward; graph ownership retains the necessary input.

## Actual execution

Two cold builds reproduced all16 object files and the857-function executable:

| Item | SHA-256 |
| --- | --- |
| Exact common854 parent source | `f5ef75009dc6d83b5af5166315e6bebdf6badd9ab902eb9cfc3bc8ed55090a52` |
| Typed-sign source | `62a4ec4e54e31fc8477407439fd4c692a82f95cc68dd929e28bfd7700b8d16e6` |
| Typed-sign executable | `b67a7c8835a9773e670369cb68f1d652c26283fbdb18b550bf54764f08102d41` |

The fixed PyTorch2.15.0 CPU reference passed the original eleven provenance
checks, with AVX2 and one reference thread. The successful run covers198
forward cases and196,632 elements, including every F16/BF16 encoding, all
F32/F64 exponent classes, random words, vector tails, rank0–4 layouts,
physical storage and logical element order. It also covers18 differentiation
cases,72 seeded backward rounds,25 graph compositions, input/output mutation,
retained nonleaf views, gradient clearing/rematerialization, invalid suffix
rollback and same-frame result references. All seven real allocation-shortage
controls restore the original OS limit, replay the identical failed request,
and check complete ownership rollback and successful recovery. The F32 AD
resource case also runs backward after recovery. There are3,252 native frames.

Two earlier harness failures are retained. The first requested Torch's
`retain_grad` without issuing native command93. The second used the
leaf-only command11 to read a retained nonleaf gradient. The successful
qualifier issues command93 and obtains the public gradient tensor through91,
then checks its shape, strides, logical bytes and physical storage. The HIA
source and executable are unchanged across all three runs.

An independent review also exercised all256 possible Bool constructor bytes
and one combined256-byte input. The native factory accepts exactly0/1 and
rejects the other255 requests with status7 and complete owner rollback.
The two accepted scalar sign results match Torch. Torch's broader raw-Bool
construction is recorded separately; this change retains the native factory's
canonical0/1 input contract.

Full original builds, native streams, reference buffers, source snapshots,
failed attempts and the successful report are under
`validation/typed-sign-20261204`. Complete declaration/system closure counts
remain unchanged. Other differentiable dtypes, higher-order AD, complex
sign/sgn, out/in-place variants and other hardware remain implementation work.

## Reproduce

`project.py` requires the exact common854 source produced by
`rounding_gradients/parent.py`. It changes only `unary`, adds three HIA
functions, checks every other function body, and inverts to the complete parent.

```sh
python3 -I -S -B tools/current_runtime/typed_sign/project.py \
  --parent-source "$COMMON854/aggregate.hepta" --output "$WORK/sign"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/sign/source/manifest.json" --source-root "$WORK/sign/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$WORK/sign/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/typed_sign/qualify.py \
  --repository "$PWD" --build "$WORK/sign/native" \
  --parent-build "$COMMON854/native" --parent-source "$COMMON854/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$WORK/sign-qualification"
```

The callable qualifier accepts an explicit source verifier so a final combined
image can reproduce its entire source and execute these same numerical,
ownership and resource assertions without changing their expectations.
