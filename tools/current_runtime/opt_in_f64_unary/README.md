# Native F64 square, reciprocal and sign

This component implements three F64 tensor operations in HIA and composes them
with an explicit current-runtime parent. Command 3 uses operation 16 for
`square`, 17 for `reciprocal`, and 18 for `sign`. The checked unary dispatcher
selects the new path only for F64 inputs and these three operation numbers;
every other request continues through the parent's original route.

The native implementation supports contiguous, zero-offset, no-gradient F64
tensors of rank 0–4, including scalars and empty tensors. Results retain F64,
have the Torch output geometry, and own independent Storage and Version
objects. Square and reciprocal preserve NaN sign/payload while quieting
signaling NaNs. Sign returns positive zero for either zero sign and for NaNs,
and the correctly signed one for every other input. Existing HIA `mul64` and
`div64` perform the arithmetic; Python and Torch are qualification tools.

The new source contains two functions. It was composed with the 813-function
CPU/spatial/axis candidate into **815 functions in 16 freshly compiled units**.
The fixed native compiler, linker, module limits, guarded stack and application
resource budgets remain in force.

| Identity | SHA-256 |
| --- | --- |
| Exact 813 parent source | `ae87d68f5696a718032bdbca28e040bd27fea155f2d14db68ccdbb1bfdd50eb5` |
| Composed 815 source | `7e6b7ce30b8cc46bf546456da94b23f97839a51ebe44c0b819f5113355020f44` |
| Composed 815 native ELF | `cb05aa69e76f08d7f662018917a8e93aa40f9bcbd16333a6b592964a54ca8e09` |

## Actual qualification

The fixed official Torch 2.15.0+cpu reference ran on CPython 3.12, with ATen AVX2
and one Torch thread. All eleven original provenance checks passed. The native
image passed **207 exact numerical cases**, 69 for each operation. These cover
all 2,048 exponent classes with both signs and four mantissa boundaries, random
64-bit words, normal/subnormal thresholds, underflow/overflow neighborhoods,
NaN payloads, infinities, signed zeros, vector-tail lengths, scalar/empty shapes
and rank-four shapes. Each comparison reads actual native storage, verifies
shape/stride/dtype, checks independent Storage/Version objects and unchanged
input bytes, and releases the input before rereading the outputs.

The same run passed 16 whole-owner state-preserving refusals, three
successful-prefix/invalid-suffix rollback controls, a native square → reciprocal
→ sign chain using same-frame result references, and three predecessor F32
checks. Three separate native processes then reached real allocation failure
under a measured address-space limit. Every process preserved the entire owner
on refusal and executed the identical request successfully after restoring its
original limit. The run retained 2,159 request/response frames.

The unchanged common CPU qualifier then passed on the **same 815 ELF**:
**1,093 cases, 95,351 elements and 11,601 frames**, including the prior F64
rounding/frac paths, copysign, integral reductions, original refusal controls
and the explicitly composed F32 square adjoint. This is a separate regression
run; its cases are not counted as new F64 operator coverage.

The initial control setup attempted a public F64 view construction that the
exact 813 parent still refuses. Its failure and raw streams are retained in the
evidence bundle. The final control records four inherited constructor refusals
and reports **zero executed unary-layout guards** for those unavailable views.
The numerical cases and native source were unchanged by that correction.

Noncontiguous/offset F64 operation support, F64 autograd and the full dtype/API
contracts remain separate implementation requirements. This component earns no
whole-schema or whole-system acceptance count. The combined-image regression
result and the exact receipts are under
[`validation/f64-unary`](../../../validation/f64-unary).

## Reproduction

`project(parent_bytes)` is a composable source transformation. It adds the two
native functions and one guarded route inside `unary`, preserving the complete
old fallback. It rejects duplicate projection and ambiguous dispatcher sites.
The CLI requires the exact parent digest:

```sh
python3 -I -S -B tools/current_runtime/opt_in_f64_unary/project.py \
  --parent-source /absolute/path/to/parent813.hepta \
  --parent-sha256 ae87d68f5696a718032bdbca28e040bd27fea155f2d14db68ccdbb1bfdd50eb5 \
  --output /new/f64-unary-source

python3 -I -S -B tools/current_runtime/build.py \
  --manifest /new/f64-unary-source/source/manifest.json \
  --source-root /new/f64-unary-source/source \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker \
  --output /new/f64-unary-build

/absolute/path/to/pinned-python -I -B \
  tools/current_runtime/opt_in_f64_unary/qualify.py \
  --repository /absolute/path/to/HeptaTorch \
  --build /new/f64-unary-build \
  --parent-source /absolute/path/to/parent813.hepta \
  --install-report /absolute/path/to/actual-pytorch-install.json \
  --output /new/f64-unary-review
```

The qualifier requires the built complete source to equal `project(parent)`,
checks the fresh build's source/object/image identities and process stream
completion, invokes the original pinned Torch provenance checks, and rereads
the image and source after actual execution. Its OOM probes restore the original
process resource limits before retrying and releasing every created tensor.
