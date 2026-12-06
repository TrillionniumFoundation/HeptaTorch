# F64 unary operations on strided tensors

This native extension enables F64 `square`, `reciprocal`, and `sign` on valid
rank 0–4 strided tensors. Command 3 continues to use operations 16, 17, and 18.
The HIA implementation reads each logical element through `tget` and writes
an independent output through `taddr`. The existing native
`integer_pointwise_layout` chooses the compact output order used by the fixed
Torch reference. Transposes, positive offsets, gaps, overlapping and zero
strides, singleton dimensions, channels-last layouts, and empty inputs use
the same native path.

The source transition changes only `opt_in_f64_unary`. Its former
contiguous/zero-offset admission is removed and output layout selection is
added after allocation. The F64 word function, multiplication, division,
typed allocation, logical accessors, and layout functions retain their
original bytes. The existing no-gradient requirement is unchanged.

`source-contract.json` fixes the original function and all eight reused
dependencies. `project.py::transform(parent)` applies this exact transition
to a composed parent only when all those function identities match. The
whole source inverse restores every parent byte, and `source_report` verifies
that all unrelated functions and the entire function inventory are unchanged.

## Build

For the original 851-function round parent:

```sh
python3 -I -S -B tools/current_runtime/opt_in_f64_unary_strided/project.py \
  --parent-source "$ROUND851/aggregate.hepta" --output "$WORK/source-build"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/source-build/source/manifest.json" \
  --source-root "$WORK/source-build/source" \
  --compiler "$COMPILER" --linker "$LINKER" \
  --output "$WORK/source-build/native"
```

The common CPU composer can instead call `transform` on its complete source,
partition that returned source with the existing `partition.py`, and build
every object with `build.py`. Qualification accepts that exact composed
transition through `--composed-parent`; it checks the actual parent build,
complete parent bytes, and complete candidate bytes before execution.

## Verification

```sh
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$HEPTA_TORCH_PYTHON" -I -B \
  tools/current_runtime/opt_in_f64_unary_strided/qualify.py \
  --repository "$PWD" --build "$BUILD/native" \
  --parent-build "$PARENT/native" --parent-source "$PARENT/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$WORK/qualification" \
  --composed-parent
```

Omit `--composed-parent` for the original 851-function parent. The runner
retains the original eleven pinned Torch installation checks. It compares
physical output storage and logical output words separately, checks output
strides against actual eager Torch, and verifies distinct Storage/Version,
unchanged source bytes and descriptors, complete input release, and terminal
owner counts. The layouts include all rank-four axis permutations and 64
deterministically seeded arbitrary geometries; their values include random
64-bit words, signed zeros, subnormals, infinities, and NaN payloads.

The same image executes all 207 original dense numerical cases, the original
three F32 predecessor operations, the four original F64 view recipes with
explicit numerical successors, same-frame result references, invalid/stale
tokens, successful-prefix rollback, and three actual strided allocation
failures followed by limit restoration and successful identical-request
recovery. Output metadata and exact result bytes are checked again after all
input handles are released.

## Executed result

The common 854-function round/arg/round-AD/strided-round parent was composed
with this transition and cold-built into 16 native units. Source SHA-256 is
`f1e871e694975c6ec2f75313f9def18856f0312307695acc761de47a0b6aa3eb`;
ELF SHA-256 is
`400238a13b8bf4b418b253fa14603cccde3b4ebc9385fc017b3223ba20f658a8`.
This exact image passed **480 strided cases / 11,409 elements**, including
**447 cases refused by the exact parent**, **207 original dense cases**,
**24 control rows**, and **three real allocation-failure/recovery controls**.
All eleven original oracle provenance expressions passed. The raw record has
6,880 frames: 5,785 candidate frames and 1,095 unchanged-parent frames.

The complete build, source, actual native process receipts, raw protocol
transcripts, Torch result words, resource owner captures, and source-bound
summary are retained under
[`validation/f64-unary-strided-20261204`](../../../validation/f64-unary-strided-20261204).
The previous 851-parent attempt completed its strided/control/resource stages
but was terminated with exit 137 during dense regression. Its incomplete
original output and source/build remain in a separately identified archive;
that attempt receives no complete qualification status.

These checks cover the stated CPU tensor profile. They do not register full
PyTorch declarations, F64 derivatives, or system contracts as complete.
