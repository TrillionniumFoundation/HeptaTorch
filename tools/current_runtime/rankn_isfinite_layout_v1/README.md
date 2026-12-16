# Four-dtype `isfinite` layout repair

This isolated module repairs an observed output-stride mismatch in the existing
F32, F64, F16 and BF16 `isfinite` entries. It composes on the exact 2,544-function
runtime and produces 2,547 functions. The fixed toolchain cold-built all 46 units;
the exact 12-case regression now passes on the resulting native image. Broader
same-image classification qualification remains separate.

## Observed defect

For shape `[2, 1, 3, 1, 5]`, strides `[15, 500, 1, 900, 3]`, and storage offset 2,
the previous four floating classification entries produced `isfinite` strides
`[15, 500, 1, 900, 3]`. Actual pinned Torch `2.15.0+cpu` produces
`[15, 30, 1, 30, 3]`. The baseline was executed again and retains
`FAIL_EXISTING_CLASSIFICATION_LAYOUT_PARITY`: four stride mismatches in 12
classification calls. Its values, shapes, offset and physical result bytes agreed.

The same fixed inputs and literal actual Torch expectations were then executed
on the repaired image: all 12 `isnan`/`isinf`/`isfinite` cases passed, with full
public-query checks, complete 84-word Tensor decoding, complete live Owner
populations, unchanged source witnesses and final reclamation. Both processes
reached EOF with empty stderr. The public test adapter was also actually run
against both images with the same predicates.

## Native change and complete inverse

Only three existing layout functions are replaced:

| Layout entry | Retained complete original alias |
| --- | --- |
| `rankn_f32_classify_layout` | `rankn_isfinite_layout_previous_f32` |
| `rankn_f64_classify_layout` | `rankn_isfinite_layout_previous_f64` |
| `rankn_half_classify_layout` | `rankn_isfinite_layout_previous_half` |

Each wrapper passes action 2 to its original layout function when the caller's
action is 3. Every other layout action passes through unchanged. The caller's
action remains 3 for the original classification value and fill functions.
Consequently this is a geometry correction: `isfinite` still computes its
original native `isfinite` values.

The composer checks all three historical function bodies and the entire
72-function transitive layout dependency closure. Removing the three appended
aliases and replacing the wrappers with those complete bodies restores every
byte of the pinned parent. Exactly 2,541 old function bodies remain unchanged;
the other three old bodies remain complete under their aliases. All dispatchers,
allocators, value/fill kernels, error admission and gradient-input refusals remain
the original bytes. There is no new opcode or action.

## Why the layout follows the absolute-value comparison path

The fixed upstream [TensorCompare implementation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorCompare.cpp)
forms floating `isfinite` from `(self == self) * (abs(self) != infinity)`.
The existing action-2 layout already performs the absolute-value layout step
followed by scalar-comparison output layout. The previous action-3 entry used
only the ordinary comparison layout, which can preserve arbitrary singleton
strides on a dense permuted input.

The [fixed TensorIterator source](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
first considers contiguous, channels-last and equal-stride dense fast paths.
Its remaining path orders axes by input strides and allocates compatible output
strides. A scalar comparison does not have the same-shape fast path of an
ordinary unary/same-input comparison. The final Bool multiplication orders the
already produced intermediate tensors rather than the original input.

Fresh actual intermediate capture covers all 272 floating inputs in the
648-fixture exploratory population, including ten existing-refused F32 AD
inputs, plus 48 explicit singleton/empty/gapped geometries. Across these 320
inputs and 1,600 actual calls, `eq(x,x)` and `abs(x)` had identical geometry;
`abs(x) != infinity`, their Bool product, and direct `isfinite(x)` had identical
geometry. Product and direct `isfinite` had identical complete snapshots. This
is bounded runtime evidence alongside the source analysis, not a claim that
every possible geometry has been exhaustively enumerated.

The complete 648-fixture assessment identifies 262 existing noAD floating
inputs, ten F32 AD inputs whose old refusal is unchanged, and 376 Bool/I64
inputs whose existing routes are untouched. The complete exploratory capture
includes nonfinite payloads, signed zero, all 65,536 F16 and BF16 bit patterns,
all 256 Bool byte values, scalar and empty inputs, retained F32 graph structures,
and representative layouts through rank 64.

A separate hypothesis was rejected and remains recorded: `logical_not(x)` and
scalar `eq(x,0)` have equal value bytes but different output strides for 18 of
these inputs. The combined exploratory report retains its FAIL status. The
separate literal readback finds zero `isfinite` intermediate-layout mismatches;
the rejected scalar-equality geometry hypothesis is not used by this repair.

## Exact build identities

| Artifact | SHA-256 |
| --- | --- |
| Complete parent, 2,544 functions | `7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e` |
| Complete repaired source, 7,901,524 bytes | `021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb` |
| Repaired native ELF, 9,523,200 bytes | `6cc7329d9da51866db95ff77b3b65b5490a71e71ac50907a8ea6230f5b767ee5` |
| Complete 46-unit native build report | `123609d2a7fcbde0b15ba863a3aaeeb23bfef143880f6d13df97f3fe4832a888` |

The complete native-object reader rechecks every compiler input/output, every
compiler/linker EOF and empty stderr, all ordered linker objects and the actual
ELF bytes. The outer resource supervisor observed 75,534,336 allocated bytes,
32.24 seconds, and a minimum 1,655,877,632 free bytes on the output filesystem.
All six package inputs were unchanged throughout the cold build.

`build.py` is the complete preceding logical-binary build driver with six
literal module/name/parent bindings. `derive_build.py` checks the entire original
driver's fixed hash and restores every original byte through its inverse.

```sh
python -I -S -B tools/current_runtime/rankn_isfinite_layout_v1/derive_build.py
python -I -S -B tools/current_runtime/rankn_isfinite_layout_v1/build.py \
  --parent "$PARENT2544_SOURCE" \
  --compiler "$FIXED_COMPILER" \
  --linker-image16 "$FIXED_IMAGE16_LINKER" \
  --output "$FRESH_BUILD_OUTPUT"
```

Actual build root: `/tmp/HeptaTorch-isfinite2547-build-v1`. The executed native
image and complete report are `native/heptatorch` and `native/build.json` below
that root. Reproducible paired regression instructions and exact qualification
boundaries are in `tests/rankn_isfinite_layout_v1/README.md`.
