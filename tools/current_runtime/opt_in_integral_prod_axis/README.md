# Native Bool and I64 product over a selected axis

Command **130** implements `aten::prod.dim_int` for an explicit single axis,
with `keepdim=False` or `True`, on the runtime's Bool and I64 CPU tensors.
This extends the last-axis-only implementation in PR #112. The kernel handles
every positive and negative axis of ranks 1–4, plus dimensions 0 and -1 of a
scalar. Output dtype is I64, including for Bool input.

The kernel reads logical elements with the existing native `tget` primitive,
so transposes, positive offsets, zero strides and overlapping views use their
actual storage layout. Each reduction multiplies in wrapping 64-bit integer
arithmetic. A zero-length reduction emits the multiplicative identity one;
zero-sized remaining dimensions produce an empty output. The result has new
Tensor, Storage and Version identities and remains readable after the input
and its backing tensor are released.

## Wire interface

Each command is the existing eight-word record:

| Word | Meaning |
| --- | --- |
| 0 | Opcode 130 |
| 1 | Public Tensor token, including a valid same-frame result reference |
| 2 | Signed dimension encoded as two's-complement u64 |
| 3 | `keepdim`, exactly 0 or 1 |
| 4–7 | Reserved, all zero |

The original typed command completion path publishes the result and performs
the same transactional owner management as other tensor commands. Invalid
dimensions, unsupported dtype, invalid `keepdim`, and nonzero reserved words
return status 7. Invalid or released public tokens return status 1. A failure
after a successful command in the same frame restores the complete owner.

## Composition and build

`project.py` provides `project(parent_bytes)` for combining this implementation
with another current-runtime candidate. It adds opcode 130 to the existing
entry predicate while retaining its prior opcode range exactly, retains the entire previous predicate dispatcher
under `integral_axis_previous_command`, and adds the native kernel and command
wrapper. It rejects duplicate application and an unrecognized routing site.
No preexisting numeric function is replaced. The standalone CLI requires an
explicit parent source SHA-256:

```sh
R=tools/current_runtime
D=$R/opt_in_integral_prod_axis
python3 -I -B "$D/project.py" --parent-source "$PARENT_SOURCE" \
  --parent-sha256 "$PARENT_SHA256" --output "$P/source"
python3 -I -S -B "$R/build.py" --manifest "$P/source/manifest.json" \
  --source-root "$P/source" --compiler "$COMPILER" --linker "$LINKER" \
  --output "$P/build"
"$HEPTA_TORCH_PYTHON" -I -B "$D/qualify.py" --repository "$PWD" \
  --candidate "$P/build/heptatorch" --install-report "$INSTALL_REPORT" \
  --output "$P/qualification"
"$HEPTA_TORCH_PYTHON" -I -B "$D/resources.py" --repository "$PWD" \
  --candidate "$P/build/heptatorch" --install-report "$INSTALL_REPORT" \
  --output "$P/resources"
```

The qualifier executes 60 input families over all their signed dimensions and
both `keepdim` values: 648 comparisons against the unchanged, SHA-pinned
PyTorch 2.15.0 CPU provenance gate. It compares public and physical bytes,
shape, strides, dtype, ownership, input preservation and release survival.
Separate controls exercise invalid arguments and dtypes, same-frame result
references, a successful prefix followed by an invalid suffix, and recovery.
Every invocation records the actual executable hash and complete command
transport; the same qualifier can therefore run on a composed image.

`resources.py` lowers the actual native child's `RLIMIT_AS`, retaining outputs
until allocation is refused, and verifies that the entire physical owner is
unchanged by that failure. It restores the original limit and retries the
identical request bytes. Both Bool and I64 controls compare the recovered
16,384-word result with the pinned real Torch reference. The standalone build
passed both controls; each reached status 3 on its third attempt, restored the
original limit, and completed the identical request successfully. Actual limit
and process receipts are retained with the numerical qualification evidence in
[`validation/integral-axis-product/`](../../../validation/integral-axis-product/).

The operation has the existing rank, shape, allocation and work limits of the
native runtime. Explicit output dtype, `out=`, other dtypes/devices and a full
PyTorch frontend remain separate work. These finite tests do not close a
complete declaration or system contract in the full acceptance registry.
