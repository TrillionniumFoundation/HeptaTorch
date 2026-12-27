# Native storage layout client R49

This package exposes existing HIA memory-format kernels through both selected
Python clients. It changes three Python files and leaves all 82 HIA source files,
64 compilation units, and the native executable unchanged.

The input is the complete `current96_cast_int64_r48_v1` assembly. The exact native
image is 16,613,376 bytes with SHA-256
`38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267`.
It contains 4,433 functions, 45,199 blocks, and 212,469 instructions. No native
compilation is needed for this client routing change.

## Closed frontend gaps

The matching client already implemented `Tensor.is_contiguous`,
`Tensor.contiguous`, and the `memory_format` argument to `Tensor.clone`, but its
shared guard rejected storage types that the pinned native kernels can copy.
Its default half-precision clone also used an older opcode that rejected
transposed half and bfloat16 inputs.

The canonical client exported memory-format constants and contained the copy
helper used by `to`, but lacked the public layout query, contiguous method, and
clone argument parser. Its functional `clone` wrapper also did not forward
arguments. This overlay adds that transport surface and forwards the functional
call to `Tensor.clone`.

All numeric data movement is performed by native HIA opcodes 143 (clone),
144 (layout query), and 145 (contiguous copy). Python only validates the admitted
domain and sends commands. The contiguous identity path returns the existing
Python object after opcode 144, avoiding an extra owned public reference from
opcode 145.

## Supported domain and retained limits

| Domain | Behavior |
| --- | --- |
| Existing float32, float64, int64, bool | Matching admission and default clone branches are retained. Canonical no-argument legacy clone still uses its original opcode 18 fallback. |
| float16, bfloat16, uint8, int8, int16, int32 | Layout methods and default/explicit clone admitted at resulting rank 0 through 4 when `requires_grad=False`. |
| complex32 and all four float8 storage types | Same untracked rank 0 through 4 admission, with exact byte preservation. |
| complex64 and complex128 | Remain excluded from the new layout surface. Native nonempty copy paths reject these types with status 7. A successful query or empty copy alone does not qualify a dtype. |
| Rank 5 through 64 | Remains rejected by the public layout guard. The short native boundary probe rejected all 60 ranks for the representative half storage input. |
| High-rank parent squeezed to rank 0 through 4 | Admission follows the resulting native descriptor. The Python `_rankn` flag alone does not determine the native descriptor domain. |
| New storage types with `requires_grad=True` | Remain excluded from the added public layout domain, including under `no_grad`. Existing tracked/default fallback branches are unchanged. |
| `channels_last` | Admitted for rank 4; native code owns layout conversion. |
| `channels_last_3d` | Remains unsupported by these native layout kernels. |

The exploratory half and bfloat16 leaf probe observed a working one-step native
clone backward. It also found unsupported tracked view transitions. This package
does not claim general half-precision autograd support.

## Validation

Both clients pass 268 layout/ownership/boundary cases and 31 functional clone
cases. Both original clients show the expected 66 method rejections in 22
baseline cases. The apply review passes 18 acceptance/rejection checks.

The qualification uses independent input bit patterns, coordinate byte gathering,
shape/stride formulas, and ownership invariants. It does not run PyTorch: each
result explicitly records `torch_executed=false`. Coverage includes:

- 15 admitted storage dtypes; scalar and ranks 1 through 4; transpose, permutation,
  a stepped view, nonzero storage offset, overlap, an empty view, and unusual
  singleton strides.
- Exact float16/bfloat16 signed zero, infinity, quiet/signaling NaN payloads;
  float32/float64 bit patterns; integer extrema; complex32 component bits; and
  arbitrary float8 storage bytes. Comparisons use byte equality.
- Default clone, explicit preserve/contiguous/`None` clone, and rank-4
  `channels_last`. Dense view strides are retained for preserve format;
  stepped and overlapping inputs produce a dense destination.
- Already-contiguous identity, distinct clone storage/version identities,
  independent fills, and destination validity after source and root release.
- Rank 5 through 64, complex64/128, tracked half/bfloat16, invalid arguments,
  unsupported formats, F32/F64 backward, and `no_grad` controls.
- Functional clone forwarding and positional/keyword argument rejection.
- Complete before/after 82+14+14 membership, exact transform preimages,
  missing/extra/changed files, symlinks, overlapping paths including `..`,
  changed specifications, and unchanged original input after each apply test.

The full results and every native trace member are indexed in `QUALIFICATION.json`
and `qualification/WIRE_FILES.json`. The raw stream archive is
`qualification/NATIVE_TRACES.zip`. The complete input and output identities are
independently pinned by `SPEC.json`; `apply.py` verifies the parent specification,
all source/client members, and the complete output before reporting success.

The matching candidate's first matrix used an earlier assembly directory. Its
14 client file identities are byte-for-byte identical to the final matching
output; the later change only added the canonical functional forwarding wrapper.
Evidence assembly verifies this relationship using all 14 identities.

## Reproduction

Use a fresh destination and a native executable matching the SHA above:

```sh
python3 -I -S -B tools/current_runtime/current96_layout_client_r49_v1/apply.py \
  --base-assembly build/assembly-cast-int64-r48 \
  --output build/assembly-layout-r49

python3 -I -S -B tests/current96_layout_client_r49_v1/run.py \
  --client build/assembly-layout-r49/client14 \
  --native build/development-cast-int64-r48-recovery/cold/heptatorch \
  --native-sha256 38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267 \
  --output build/layout-r49-matching

python3 -I -S -B tests/current96_layout_client_r49_v1/functional.py \
  --client build/assembly-layout-r49/canonical-client14 \
  --native build/development-cast-int64-r48-recovery/cold/heptatorch \
  --native-sha256 38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267 \
  --output build/layout-r49-functional-canonical

python3 -I -S -B tests/current96_layout_client_r49_v1/test_apply.py \
  --package tools/current_runtime/current96_layout_client_r49_v1 \
  --base-assembly build/assembly-cast-int64-r48 \
  --repository . --output build/layout-r49-apply-review
```

Run both qualification scripts for `client14` and `canonical-client14`, each
with a distinct output directory. They run one native worker. To reproduce the
baseline rejections, run `run.py --baseline` against the original R48 client.
The discovery scripts preserve the native domain experiments separately from
the passing public client qualification.

These tests establish the stated routing and storage-copy domain. They do not
claim full PyTorch qualification or close unrelated autograd/operator gates.
Upstream preserve-format behavior is described in the
[PyTorch clone documentation](https://docs.pytorch.org/docs/main/generated/torch.clone.html)
and [memory-format documentation](https://docs.pytorch.org/docs/main/tensor_attributes.html).
