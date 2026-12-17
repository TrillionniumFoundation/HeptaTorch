# Scalar and inline Half/BFloat16 clone gradients

The complete common2757 runtime now accepts Half and BFloat16 differentiable
clone chains at ranks 0 through 4. The added 2765-function image preserves
every complete common2757 function through unchanged bodies or exact aliases.

Four rank partitions needed extension: clone selection, the typed descriptor
header, gradient validation and shape equality. Each wrapper tries its original
high-rank validator and then the corresponding inline validator. The inline
helper retains the entire original body with only the declared rank comparisons
changed. Geometry, Storage, Version, Hold and graph predicates remain required.
The composer reconstructs every byte of the complete common2757 parent.

The initial 2763-function candidate still rejected scalar clone at shape
equality. Its actual failed native request, complete Owner, diagnostic image and
successful high-rank regression were retained before adding the fourth wrapper.
The diagnostic executable is separate from the production image.

## Build

Use the exact common2757 source
`3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3`,
the fixed compiler and the image16 linker:

```sh
python3.12 -I -S -B tools/current_runtime/typed_clone_inline_v1/build.py \
  --parent /build/common2757/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/typed-inline2765
```

The complete source has 9,054,234 bytes and SHA-256
`500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44`.
The cold-built 10,465,280-byte executable has SHA-256
`723fed5a9e2832d1fc6497b0d51dd205a212c0b5964d1f483e8e243663f104f0`.

## Actual clone lifecycle gates

The new scalar/inline matrix covers both dtypes, every rank from 0 through 4,
clone depths 1 through 3 and both public and privately retained ancestors.
It collects a fresh fixed Torch reference and reuses the complete original
retained48 native case driver. The Owner decoder adds explicit inline
shape/stride words, compares all 84 descriptor words and preserves all original
Storage, Version, Hold and graph population checks.

| Gate on the same production image | Cases | Clone calls | Backward calls | Frames | Complete Owner observations |
| --- | ---: | ---: | ---: | ---: | ---: |
| New inline lifecycle | 60 | 120 | 180 | 1,110 | 840 |
| Original high-rank lifecycle | 48 | 96 | 144 | 888 | 672 |

All numerical bits and gradient Version counters match the fixed Torch
observations. The native checks include retained gradients, gradient clearing,
old public gradients surviving later updates, private ancestor release,
transaction rollback, stale capability rejection and complete graph reclamation.
Every original high-rank driver assertion runs unchanged.

Use `tests/typed_clone_inline_v1/reference.py` with the pinned Torch interpreter
and `ATEN_CPU_CAPABILITY=avx2`, then run
`tests/typed_clone_inline_v1/run.py` with `--binary`, `--reference`,
`--owner-source` and a fresh `--output`. The owner source is the complete original
normal4 restored `cloud-normal2732-four-v5/source` directory. Rerun the unchanged
`tests/typed_clone_retained_lifecycle_v1/run.py` separately on the same image.

Actual cold-build and native reports are in
`reports/typed_inline_clone2765_v1/`; the full source-admission record is
`evidence/source-admission-v1.json`. These results cover the declared clone
lifecycles. Original GCD/lcm, F64, F32 and Generator gates require their own
execution on this successor image before a shared-runtime promotion.
