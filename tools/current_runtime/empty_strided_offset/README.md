# Public empty `as_strided` offsets for F32 and I64

This native HIA transition closes the public command 111 factory gap for F32
and I64 tensors without autograd history. Empty views can preserve an exact
nonnegative `storage_offset` through `INT64_MAX`, including offsets beyond the
backing storage. Their shape and strides retain the existing signed-shape and
empty-shape validation. The original F64 path receives the same ownership
regression checks.

## Representation and ownership

The ordinary owner representation contains a byte offset and has a 1 GiB
offset bound. Its highest element offset is therefore 268435456 for F32 and
134217728 for I64/F64. An empty view above its dtype-specific bound stores
`2**63 | element_offset` in the descriptor and TensorHandle row, with zero span
and the data pointer at the shared Storage base. This extends the existing
F64 representation; it never uses a rounded float to represent an offset.
Public metadata command 13 exposes this raw runtime offset representation.

The guard requires a genuine zero dimension, zero element count, an admitted
dtype, no autograd fields, a canonical offset tag, and exact matching root
dtype, incarnation, Storage and Version ownership. A child retains the root
descriptor after the public root handle is released. Descendants can obtain a
nonempty view with an explicit valid offset; an empty high-offset parent does
not excuse invalid nonempty storage accesses. Mutating an empty view still
increments the shared Version, matching the live Torch reference.

Only these three existing native bodies change:

- `to_strided_view` routes history-free F32/I64 tensors through the checked
  constructor and preserves the original differentiable F32 route.
- `public_f64_empty_strided_view` computes the threshold from dtype width.
- `so_f64_empty_offset_live` admits F32/I64/F64 and checks the exact child/root
  dtype and canonical width-dependent tag.

The historical F64 helper names are retained to keep this source transition
small. `bind_alias`, `so_tensor_live`, command dispatch and all graph/backward
bodies remain byte-identical to the admitted parent. Nonempty construction
delegates to the original constructor. This change does not complete the
PyTorch `as_strided` schema or add differentiable high-offset views.

## Admission and cold builds

`source-contract.json` pins the complete 848-function parent, complete candidate
and all three native files. `project.py` checks the full parent hash, the exact
declared transformations, byte equality with the native files, and reversal
back to the complete parent. Other function bodies cannot change silently.

The parent source hash is
`7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157`.
The candidate source hash is
`feae0a4d3a2f6a271b18b20fe90da594ec95e67bd11890a45f86528ed893afa7`.
Two independent cold builds reproduced all 16 object files and the native
executable hash
`34f82f2fbe338ebab8fed3620f3cdc1e2f91c49e95a4639661009aa3d2ac7590`.

Example, with paths to the pinned parent and toolchain supplied locally:

```sh
python -I -S -B tools/current_runtime/empty_strided_offset/project.py \
  --parent-source "$PARENT_SOURCE" --output "$FIRST_BUILD"
python -I -S -B tools/current_runtime/build.py \
  --manifest "$FIRST_BUILD/source/manifest.json" \
  --source-root "$FIRST_BUILD/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$FIRST_BUILD/native"
python -I -S -B tools/current_runtime/empty_strided_offset/project.py \
  --parent-source "$PARENT_SOURCE" --output "$SECOND_BUILD" \
  --expected-build "$FIRST_BUILD/native/build.json"
python -I -S -B tools/current_runtime/build.py \
  --manifest "$SECOND_BUILD/source/manifest.json" \
  --source-root "$SECOND_BUILD/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$SECOND_BUILD/native"
```

## Live qualification

`qualify.py` checks both complete build records, the native source admission and
the repository's locked PyTorch installation before running public packets.
Python is a test driver and reference only; the tested executable contains the
HIA implementation. The recorded reference was PyTorch `2.15.0+cpu`, with all
11 provenance checks passing. Its complete identity and process maps are in
the raw evidence archive.

The final run covers 2037 matrix rows: 1493 accepted empty views and 544 actual
Torch errors. Each accepted row checks all 84 descriptor words, every live row
in all eight owner tables, exact storage bytes, shape, strides, dtype, tagged
offset, zero-length public reads and release behavior. Error rows check the
complete physical owner image for rollback. The matrix includes the existing
signed-empty, wide-shape and offset families for both new dtypes, dtype-width
boundaries for all three dtypes, and the F64 offset regression family.

Further live checks cover 3 alias/lifetime families, 23 protocol and original
behavior controls, and 42 deliberate ownership corruptions. The latter alter
declared words in the process's physical owner image and require native audit
error 9, exact rollback, restoration and valid ownership afterward. Two actual
`RLIMIT_AS` allocation failures require byte-identical rollback and then recover
the identical 256-view request after the original limit is restored. Across
these checks, 17880 request/response frames were captured before stdin EOF.

```sh
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$TORCH_PYTHON" -I -B tools/current_runtime/empty_strided_offset/qualify.py \
  --repository "$REPOSITORY" --build "$FIRST_BUILD/native" \
  --parent-build "$PARENT_BUILD" --parent-source "$PARENT_SOURCE" \
  --install-report "$TORCH_INSTALL_REPORT" --output "$QUALIFICATION_OUTPUT"
```

For an integrated image, a coordinator may replace the callable
`qualify.source_admission(parent, candidate)` with its strict full-image
composer verifier. That verifier must reproduce the complete integrated source
and verify these three bodies exactly. The packet, reference and owner checks
then run unchanged. The standalone CLI has no relaxed source-admission flag.

## Complete evidence readback

`replay.py` replays the recorded matrix against its saved actual Torch results
and physical owner bytes, without starting Torch or the native executable.
All 2037 matrix cases and their full descriptor/owner predicates passed. It
also decoded all 17880 recorded frames and fully verified 8084 owner reads,
representing 5651899200 uncompressed bytes. For the additional lifetime,
corruption and resource sessions, this reader checks complete transport and
physical-byte integrity; their behavioral predicates are the live qualifier's
checks.

`validation/empty-strided-offset-20261204` retains the two cold builds, original
parent build, both live qualification runs, raw transport streams, complete
compressed owner images, provenance, process maps and source snapshots in
SHA-256 checked archive parts. The second live run adds the corruption suite;
the earlier successful run is retained rather than replaced.

```sh
python -I -S -B tools/current_runtime/empty_strided_offset/archive.py verify \
  --archive validation/empty-strided-offset-20261204/archive.json
python -I -S -B tools/current_runtime/empty_strided_offset/archive.py unpack \
  --archive validation/empty-strided-offset-20261204/archive.json \
  --output "$RESTORED_EVIDENCE"
python -I -B tools/current_runtime/empty_strided_offset/replay.py \
  --repository "$REPOSITORY" \
  --evidence "$RESTORED_EVIDENCE/qualification2" --output "$READBACK_REPORT"
```

These are scoped native factory, metadata, ownership and lifetime results.
They grant no full-schema, complete autograd, GPU or full PyTorch rewrite credit.
