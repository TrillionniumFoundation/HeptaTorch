# Native typed classification donor

This package adds one HIA protocol for `isnan`, `isinf`, and `isfinite` on
Bool, I64, F32, F64, F16, and BF16 tensors of rank 0–64. It closes the missing
Bool/I64 classification domain and accepts the existing F32 gradient-bearing
input domain while producing a fresh Bool tensor without a gradient edge.

The current result is **source admission and syntax verification**. This
2,560-function donor has not been cold-compiled or numerically qualified.
Its seven additions are intended for composition onto the common runtime;
the new operations must then pass their complete actual-Torch/native gates
on that common image. The package makes no claim about untested common F64
autograd inputs or completion of the PyTorch rewrite.

## Protocol and operation-specific layouts

The eight-word record is `[60027, 1, action, input_handle, 0, 0, 0, 0]`.

| Action | Operation | Bool/I64 value | Bool/I64 output layout |
| --- | --- | --- | --- |
| 1 | `isnan` | 0 | Existing self/self unary TensorIterator layout |
| 2 | `isinf` | 0 | Existing clone Preserve layout |
| 3 | `isfinite` | 1 | Existing clone Preserve layout |

All outputs contain canonical Bool bytes. The implementation does not cast
or mutate its input. For the four floating types it calls their existing
bit-classification helpers and their distinct, repaired F32/F64/half layout
helpers. In particular, the earlier `isfinite` action-3-to-layout-2 repair
remains active; the value action itself remains 3.

The existing actual 648-input unary capture contains 376 Bool/I64 inputs.
Their `isnan` layouts equal the unary iterator layout, while `isinf` and
`isfinite` preserve different strides on eight inputs: empty stride-2,
singleton stride-2, strange empty strides, and rank-64 singleton geometry
for each integral dtype. The new collector repeats the literal three Torch
operations on all 731 fixed inputs. It does not infer a classification
layout from a constant-valued output or from `logical_not`.

Version, action range, all four reserved words, handle lookup, allocation,
response construction, and outer rollback follow the complete existing
60026 command. The only template changes are private symbols, opcode,
the action ceiling, and passing the action into the operation-specific
layout helper. Invalid versions/actions/reserved words and invalid or stale
handles still take the original refusal branches. Numerical and resource
qualification remains pending until those branches are actually exercised.

## Exact source identities and inverse

| Source | Functions | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Fixed 60026 parent | 2,553 | 7,915,321 | `4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d` |
| Typed classification donor | 2,560 | 7,932,635 | `ef7434d951eb45054b0d783d2f9444ceabd6a1c9d071784198f49deac3ddf96f` |

Six new functions and one retained command alias are added. Only the public
`command` body changes; the other 2,552 complete parent bodies are identical.
Removing the exact suffix and restoring the command alias reconstructs
every parent byte. Four whole template inverses and the complete 297-function
transitive dependency closure are checked by `compose.py`. All original
60026 and historical floating-classification entry contracts are preserved.

The namespace and opcode allocation review covers the fixed complete common
2662 source, the selected 2553 source, all 1,173 original production Python/HIA
files, and the 17 additional files at the recorded newer main revision.
The whole u64 dispatch partitions show 60027 in the legacy fallback. The
registry is maintained separately by the integration owner.

```bash
python -I -S -B tools/current_runtime/rankn_typed_classify_v1/compose.py \
  --parent /path/to/logical-not60026-source-v2/aggregate.hepta \
  --output /fresh/typed-classification-donor

python -I -S -B tools/current_runtime/rankn_typed_classify_v1/verify_source.py \
  --parent /path/to/logical-not60026-source-v2/aggregate.hepta \
  --hepta-checkout /path/to/pinned/Hepta \
  --output /fresh/typed-classification-syntax
```

The syntax check verifies all eight changed, new, or aliased bodies with the
pinned Hepta assembly parser and exact callee signatures. Its zero-valued
signature stubs are diagnostic inputs, not executable kernels or numerical
models. `build.py` retains a complete inverse to the original cold builder;
the planned qualification build is the common-runtime composition.

## Fresh actual reference population

`tests/rankn_typed_classify_v1` preserves every original input recipe from the
731-case unary population and changes only its actions to `[1, 2, 3]`.
The population contains 638 noAD fixtures and 93 existing F32 graph fixtures,
for 2,193 literal Torch calls. All 638 earlier noAD input snapshots have been
checked byte for byte: 262 floating inputs and 376 Bool/I64 inputs.

The population covers all 256 raw Bool byte patterns, all 65,536 F16/BF16
words, zeros, infinities and NaNs, empty and scalar tensors, ranks through 64,
stride and tail boundaries, gaps, overlap, broadcasts, dense permutations,
and the existing graph/inline-leaf fixtures. Input bytes, operation-specific
output bytes and geometry, fresh noAD output state, and graph identity use
the original complete collectors. Source-only, reference-only, and native
qualification are recorded separately.
