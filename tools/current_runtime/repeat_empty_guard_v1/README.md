# Empty-dimension repeat/tile SymInt guard

This stage fixes the empty-axis repeat/tile factor mismatch in the unified 2191-function native runtime. Actual CPU Torch 2.15.0+cpu rejects factors in signed `[-2^63, -2^62-1]` before multiplying by an empty dimension. The former native helper skipped this check when the source dimension was zero.

Small negative factors remain accepted on an empty dimension: `-2^62`, `-17`, `-2`, and `-1` all retain their behavior. Zero and positive factors, including `INT64_MAX`, also retain their behavior.

## Exact source transformation

`shape.hepta` is the complete authored `rankn_repeat226_shape` replacement. Its sole edit replaces the jump after an explicit factor read with unsigned comparisons for `[2^63, 3*2^62)`. This interval goes to the original status-2 error block. All other factors take the original dimension branch. Existing positive-dimension size bounds and implicit leading tile factors remain unchanged.

| Identity | SHA-256 |
| --- | --- |
| Parent: 2191 functions, 6,837,095 bytes | `8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf` |
| Guarded: 2191 functions, 6,837,493 bytes | `e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d` |
| Original helper, 4,645 bytes | `537a37fd03ef27e6eed84cb7f92bb263e3a17141327057387730dafd2c63141d` |
| Authored helper, 5,043 bytes | `643b0aef3f21a1950fc53dbed02b73a5d030b2f2fbe13abc8152837dea86ec14` |

`compose.py` verifies complete parent/helper hashes, the sole declared edit, the full helper inverse, and a complete parent byte inverse. All other 2,190 functions remain byte-identical and in the same order. No function or external runtime dependency is added. Full HIA extents, unique SSA names, native branch arities, stable inputs, and output readback are checked. The original 2038 and 2096 constructors retain their identities.

```sh
python3 -I -S -B tools/current_runtime/repeat_empty_guard_v1/compose.py \
  --parent /path/to/exact-parent2191.hepta \
  --output /path/to/new-guard-source
```

Source admission is separate from native execution. The cold-build and actual runtime comparison are recorded in `local-validation.json`.

## Primary source and observed behavior

The vendored [SymInt.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/SymInt.h) and [SymIntArrayRef.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/SymIntArrayRef.h) are exact upstream files from commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with the upstream license. The composer checks their complete Git blob identities. The inline integer boundary is defined by `SymInt::check_range` and `MAX_UNREPRESENTABLE_INT`; `asIntArrayRefSlow` rejects a heap-allocated concrete integer. Installed-wheel headers contain additional packaging guards and are not claimed byte-identical to these repository files.

The [boundary432 package](../../../tests/repeat_empty_guard_v1/README.md) executes actual Torch for six dtypes, three empty shapes, both actions, and 12 factors. It uses the unchanged original reference snapshot and native executor functions. The maintained 2,004-case population and its predicates are unchanged.

`boundary_probe.py` is a smaller actual-Torch diagnostic. Its current labels are the native mapping: 0=float32, 1=bool, 2=int64, 4=float64, 5=float16, 6=bfloat16. An earlier local diagnostic swapped only the bool/float64 labels. That original file and capture were retained outside the repository and superseded by a fresh corrected capture. The complete boundary432 package uses the pinned original mapping.

The fix closes this concrete factor-representation mismatch within the existing runtime domain. It does not enlarge dtype, rank, allocation, alias, or autograd domains, or establish a complete PyTorch rewrite.
