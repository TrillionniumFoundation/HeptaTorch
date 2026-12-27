# Native public cast autograd, r48

This increment connects public `Tensor.to` and native copy commands 108/109 to
the existing HIA F32/F64 cast-adjoint implementation. It also admits native
rank-5..64 copies from tracked inputs while gradient recording is disabled.
Forward conversion, layout, graph construction, gradient conversion,
accumulation, and retained lifetime execute in HIA.

| Property | Value |
| --- | --- |
| Base image | `2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d` |
| Result image | `38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267` |
| Result bytes | 16,613,376 |
| Native functions | 4,433 |
| Native blocks | 45,199 |
| Native instructions | 212,469 |
| Compilation units | 64 |
| Existing function bodies replaced | 10 |
| Native functions added | 2 |

All fourteen original builder limits remain unchanged. The image is 163,840
bytes below the original 16 MiB image limit. An independent cold compilation
reproduced the exact image used for the native qualification runs.

## Implemented behavior

- F32/F64 public conversions and same-dtype `copy=True` construct native
  `ToCopyBackward0` nodes for admitted rank-0..4 unary/view graphs. Exercised
  compositions include leaves, negation, transpose, permutation, and multiple
  cast branches.
- `preserve_format` preserves dense strides; explicit contiguous format
  creates contiguous output. Singleton axes may have valid noncanonical
  strides. Forward values and the gradient permutation are checked.
- F32 permutation graph kind 48 participates in native cast graph traversal
  and view adjoints, alongside the existing view kinds 10, 16, and 44.
- Same-dtype `copy=False` keeps object identity. A real copy owns independent
  Storage and VersionCounter objects. Mutating the source or destination under
  `no_grad` does not mutate its counterpart and does not invalidate the cast
  adjoint, which saves no forward data values.
- Retained output gradients and repeated backward accumulate natively in the
  correct dtype. A cast remains usable after public source/view handles are
  released, including when one of two cast branches has already been released.
- For every rank from 5 through 64, F32/F64 tracked leaf and dense strided-view
  inputs can be copied under `no_grad`. The destination is an untracked native
  leaf. Selected boundary ranks additionally exercise same-dtype and I64
  destinations with explicit contiguous layout.

The matching client is unchanged. The canonical client adds only the
`ToCopyBackward0` class and tag-25 graph-inspection mapping; no Tensor numerical
operation is implemented in Python.

## Retired-view correctness

The existing F32 view-release path retires its public Tensor row and clears
base-binding metadata while leaving a valid graph-owned descriptor. The old
normalization cast guard treated that descriptor as an invalid ordinary root.

`cast_retired_view_metadata_r48_v1` admits this state only after checking the
F32 inline view kind, live descriptor, retired Tensor token, cleared public and
binding fields, a single enabled earlier parent, positive incoming references,
an exact reference census, and matching parent dtype, element count, Storage,
VersionCounter, and offset. The existing permutation validator still checks
rank, shape, strides, and the contiguous parent. No public row is kept alive
artificially, and no reference or geometry check is bypassed.

## Recorded native qualification

`QUALIFICATION.json` and `qualification/` contain the results, complete cold
build record, public-apply result, wire-file index, and compressed native
requests and responses.

| Matrix | Matching client | Canonical client |
| --- | ---: | ---: |
| Rank-0..4 casts, layout, repeated/retained backward, release | 272 / 272 | 272 / 272 |
| Rank-5..64 no_grad copies, geometry, Storage/Version and release | 280 / 280 | 280 / 280 |
| IEEE boundaries, copy identity, mutation versions, malformed wire | 4 / 4 | 4 / 4 |
| Independent grad-mode, mutation and two-branch lifetime review | 48 / 48 | 48 / 48 |
| Total | 604 / 604 | 604 / 604 |

The published small probes were also run against the exact base image. All
eight low-rank tracked-copy probes and all eight rank-5/64 no_grad copy probes
failed there. The corresponding behaviors pass on this increment.

Numerical references are elementary index permutations, cast adjoints, and
independent host scalar IEEE packing. The clients execute no Python numerical
backend, and these runs do not execute PyTorch. The original 3,043-case private
cast-autograd matrix has not been recovered or executed.

## Reproduce

Start with the exact `2604` complete assembly produced by
`current96_unified_retained_rank_r47_v1/apply.py`. This increment verifies all
82 source files and both complete 14-file clients, applies pinned whole
function changes, checks the aggregate inverse and complete output identities,
and runs the unchanged builder's source, dependency, and partition validation.

```sh
python3 -I -S -B tools/current_runtime/current96_public_cast_autograd_r48_v1/apply.py \
  --base-assembly build/assembly2604 --output build/assembly-cast-r48

python3 -I -S -B build/assembly-cast-r48/source82/tools/current_runtime/build.py \
  --manifest build/assembly-cast-r48/source82/tools/current_runtime/source/manifest.json \
  --source-root build/assembly-cast-r48/source82/tools/current_runtime/source \
  --compiler build/toolchain/stack-module-compiler \
  --linker build/toolchain/stack-linker-session --output build/cold-cast-r48

python3 -I -S -B tools/current_runtime/current96_public_cast_autograd_r48_v1/qualify_cast.py \
  --native build/cold-cast-r48/heptatorch --client build/assembly-cast-r48/client14 \
  --output build/cast-r48-matching

python3 -I -S -B tools/current_runtime/current96_public_cast_autograd_r48_v1/qualify_rankn_no_grad.py \
  --native build/cold-cast-r48/heptatorch --client build/assembly-cast-r48/client14 \
  --output build/cast-r48-rankn-matching
```

Use `canonical-client14` and fresh output directories for the canonical client.
`qualify_contract.py` and `qualify_review.py` accept the same `--native`,
`--client`, and `--output` arguments.

## Remaining scope

This closes the measured public F32/F64 cast-entry, supported-layout,
retired-view-lifetime, and high-rank no_grad admission gaps. Active-gradient
casts above rank 4, differentiable casts involving other dtypes, and arbitrary
mixed operator graphs remain open. The full PyTorch acceptance gates and the
original 3,043-case cast matrix remain open. This package makes no full-rewrite
completion claim.
