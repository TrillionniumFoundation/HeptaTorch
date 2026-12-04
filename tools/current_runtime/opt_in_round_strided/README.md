# Native round on strided tensors

Unary command `3/27` now traverses ordinary native strided tensors and selects
the same fresh output layout as the pinned CPU Torch `round` operation. The
implementation reads input elements with `tget`, uses the existing
`integer_pointwise_layout` rule for output strides, and writes with `taddr`.
Dense permutations and channels-last layouts retain their physical order;
gapped, overlapping, broadcast and singleton layouts follow the actual
TensorIterator output order. Inputs and their shared Storage/Version remain
unchanged, and the output owns separate Storage and Version objects.

This source transition replaces **one HIA function** in the exact qualified
851-function round parent. It removes that function's canonical-stride
restriction and adds output-layout selection. Both IEEE word functions and
every unrelated function are byte-identical. The projector checks each retained
dependency, the full parent source and an exact inverse of the replacement.
All rounding, traversal, allocation and ownership execute in the native ELF.

## Actual qualification

Two cold builds reproduce all 16 objects and the executable:

- Source: `70ce1c1b46bc558da6027744d7398c67fc40bba9bfc0afc9f2a57bc254572c7c`.
- ELF: `a45eb9fcae0f3ec7120f92ae1772fc557cfebecf8285de7fdf51b5590f1fc72a`.
- Exactly one of the 16 object hashes differs from the round851 parent.

The live locked-Torch suite passes **476 layout cases / 15,180 elements**, with
**429 layouts refused by the exact predecessor**. It compares logical result
words and physical Storage bytes separately, plus complete output shape,
strides, offsets, dtype, ownership and input preservation. Cases include every
axis permutation of representative rank-two, rank-three and rank-four shapes,
gaps, offsets, equal strides, overlap, zero strides, singleton axes, empty
tensors and channels-last layouts. Both no-grad F32/F64/I64 views and the
existing reachable F16/BF16 layouts are exercised.

The same executable also passes the unchanged original **120 cases / 194,602
elements**, including all 65,536 encodings of each 16-bit floating dtype. Five
actual strided allocation-shortage controls require unchanged owner state on
failure, exact address-space limit restoration, successful repetition of the
same request, every live result's numerical and physical contents, and complete
release. Same-frame round-to-round composition, failed transaction prefixes,
stale tokens, Bool refusal and gradient refusal are retained.

Half layouts are constructed through the existing F32-view then preserve-format
cast interface; the qualifier records the actual post-conversion layout and
materialization. This change does not introduce a Half view constructor.
The existing no-gradient, decimal-places-zero CPU contract remains in force,
including the fixed AVX2 BF16 NaN convention and native allocator/work limits.

The extended empty-view fixture also checks the existing current800 F64 tagged
offset representation at element offset `2^30`. The F64 strided round succeeds
with an independently allocated empty output. The unchanged public111
constructor refuses the corresponding F32/I64 views, and the F32 prerequisite
for Half conversion, with status 3 before round is reached. Eight explicit
parent/candidate constructor-boundary records preserve this remaining gap.

## Reproduce

Use the pinned compiler, session linker and Torch environment from
`docs/current-runtime.md`. Preserve the venv Python path.

```sh
python3 -I -S -B tools/current_runtime/opt_in_round_strided/project.py \
  --parent-source "$ROUND851/aggregate.hepta" --output "$STRIDED1"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$STRIDED1/source/manifest.json" \
  --source-root "$STRIDED1/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$STRIDED1/native"

python3 -I -S -B tools/current_runtime/opt_in_round_strided/project.py \
  --parent-source "$ROUND851/aggregate.hepta" --output "$STRIDED2" \
  --expected-build "$STRIDED1/native/build.json"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$STRIDED2/source/manifest.json" \
  --source-root "$STRIDED2/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$STRIDED2/native"

ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
OPENBLAS_NUM_THREADS=1 "$HEPTA_TORCH_PYTHON" -I -B \
  tools/current_runtime/opt_in_round_strided/qualify.py \
  --repository "$PWD" --build "$STRIDED1/native" \
  --parent-build "$ROUND851/native" \
  --parent-source "$ROUND851/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$QUALIFICATION"
```

Complete actual build, execution, constructor-boundary and original failure
records are retained in `validation/round-strided-20261204`. The first test run
encountered the pre-existing high-offset constructor refusal. The second
captured an owner snapshot before an intervening metadata command. The final
qualifier explicitly tests the constructor boundary and captures rollback
snapshots immediately before the tested transaction; the native implementation
and numerical comparisons stayed unchanged across all three runs.
