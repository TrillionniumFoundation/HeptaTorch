# Common HIA round and floating argmin/argmax runtime

This source composition brings nearest-even round and floating axis
argmin/argmax into one native CPU executable. It combines the established
five-dtype round implementation with the four-dtype floating arg reduction
and the shared integer reductions, scans, and count-nonzero implementation.
All tensor arithmetic, indexing, allocation, ownership, and frame execution
remain HIA. Python builds source partitions and compares native execution
with the separately installed, pinned PyTorch reference.

## Source composition

`compose.py` starts with the exact preserving-profile 848-function source
`7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157`.
It independently reproduces the historical 851-function round source and
850-function floating-arg source using their pinned native transformations.
It proves that their changes touch disjoint functions, adds the three round
functions to the floating-arg image, and verifies every resulting function.
Reversing the round changes restores the complete historical floating-arg
source byte for byte. The original component projectors and verification
files retain their original contents and identities.

The result has 853 functions in 16 native compilation units:

| Item | SHA-256 |
| --- | --- |
| Combined source | `e5450f4d29c611cd3d857a9ec872cd8d28d2abb18ee7c8ed188a04c82940a9fd` |
| Cold-built executable | `e31fc0b004afae753b12ba0f0421c9fdadbc55d1b4ccdd1ea0848cc2c4518eae` |

The two actual cold builds reproduce every object and the final executable.
The common image passed all 13 selected suites: 12,321 finite matrix cases,
21 actual allocation-exhaustion controls, and five additional mixed pipelines.
The complete run contains 124,766 native protocol frames. The initial build
also passed a separate complete round replay; those repeated cases and five
additional resource controls are recorded separately from the common total.

| Matrix | Cases |
| --- | ---: |
| Five-dtype nearest-even round | 120, with 194,602 result elements |
| Floating argmin/argmax | 2,400 |
| Integer argmin/argmax | 1,384 |
| Integer cumulative scans | 668 |
| Count-nonzero | 1,064 |
| Six-dtype any/all | 3,648 |
| Integer axis product | 648 |
| Integer axis extrema | 1,296 |
| Common CPU and square backward | 1,093 |

Matrix rows include the original expected-error cases. Each row is checked
against its unchanged expected numerical, metadata, or refusal behavior.

## Build and reproduce

Use the pinned native compiler, session linker, independent Torch environment,
and installation report from `docs/current-runtime.md`. The parent build and
its aggregate source must be the exact 848 image identified above. All output
directories below must be new. Keep the venv Python entry path unchanged.

```sh
python3 -I -S -B tools/current_runtime/unified_round_arg/compose.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$WORK/build1"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/build1/source/manifest.json" \
  --source-root "$WORK/build1/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$WORK/build1/native"
python3 -I -S -B tools/current_runtime/unified_round_arg/compose.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$WORK/build2" \
  --expected-build "$WORK/build1/native/build.json"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/build2/source/manifest.json" \
  --source-root "$WORK/build2/source" --compiler "$COMPILER" \
  --linker "$LINKER" --output "$WORK/build2/native"
python3 -I -S -B tools/current_runtime/unified_round_arg/run.py \
  --repository "$PWD" --build "$WORK/build1/native" \
  --second-build "$WORK/build2/native" --parent-build "$PARENT848/native" \
  --parent-source "$PARENT848/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --torch-python "$HEPTA_TORCH_PYTHON" \
  --output "$WORK/qualification"
```

The run coordinator invokes 13 suites, at most two concurrently, with AVX2
and one-thread reference settings. It stores every process exit, stdout,
stderr, protocol transcript, physical owner capture, and reference receipt.
It compresses each completed suite and reads every archive member back to
check its full byte count and hash before reclaiming temporary raw files.
`--retain-uncompressed` additionally preserves the expanded working files.

## Numerical and ownership checks

`qualify.py` provides a separate admission for the exact combined source and
fresh build. It invokes the original pinned case, control, and resource
functions without changing their numerical or lifecycle assertions. The
matrix includes the exhaustive F16/BF16 round corpus, F32/F64 IEEE boundaries,
floating argmin/argmax NaNs and ties, arbitrary-axis integer reductions,
scans, count-nonzero, six-dtype logical reductions, and the common CPU suite
with seeded square backward.

The new mixed suite submits round, argmax, cumsum, and count-nonzero in the
same native frame for all five round dtypes. It compares all intermediate
physical result buffers with eager Torch, checks fresh Storage/Version,
releases intermediate inputs before reading the last result, and checks
that a later invalid axis rolls back a successful multi-operation prefix.
Actual address-space exhaustion separately tests round and floating/integer
arg and scan allocation failure, unchanged owners, restored limits, and
successful identical-request recovery.

Execution receipts under `validation/unified-round-arg-20261204/` describe
the completed suites and the exact image they ran. The existing component
profiles still define rank, layout, dtype, and derivative support; full
PyTorch declaration and subsystem acceptance requires the corresponding
complete contracts.
