# Typed CloneBackward in the complete common2712 image

This source composition integrates the complete Half/BFloat16 clone kernels with the common2712 F32 overlap and F64 seed implementation. The fixed parent has 2,712 functions and SHA-256 `5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026`. The composed HIA has 2,750 functions, 9,029,915 bytes and SHA-256 `bb4f113a78338203bfa4e0df462c51f1af9b5219d1dd0f192bc6c3dd7fd8cacb`.

The typed kernels come from the six complete pinned `typed_clone_v4` producer files. All fifteen original donor clone transformations are inverted and roundtripped. Fifty-two of fifty-three complete direct native dependencies match common2712 exactly; the remaining dependency is the current overlap-aware backward dispatcher, whose complete body is retained under an exact fallback alias. The donor emission record keeps its original 2696/2732 lineage and its original bytes.

## Integration behavior

The existing common command body supplies overlap-aware F32 leaf admission and gradient publication. Its complete body is copied before adding the typed leaf routes. Retain enabling keeps its distinct original predicate, and the F32 retained-target fallback keeps its complete original validation.

Typed private-clone retention is applied only at the two existing `graph_collect_since` row-release sites. The full `tensor_row_release` implementation and its other direct callers retain their current behavior, including F64 Saved-value lifetime handling. This scope is checked explicitly by `verify_source.py`.

The resulting source contains 38 additions: new helpers and declaration-only aliases. Fifteen original functions are replaced and all 2,697 other original functions remain byte-identical. The complete inverse recovers every original parent byte, including function order and separators. The original source checker verifies every added/replaced function, all blocks, the complete call graph and all 449 transitive dependencies; the typed read-only structural closure contains 89 functions.

## Actual source checks and remaining execution gate

The complete composer and source-only build driver executed successfully. Nine damaged-input controls were rejected, and the three original direct row-release callers were verified intact. The new composer is a fully invertible specialization of the complete donor composer. The build wrapper derives the unchanged original image16 compiler/partition/linker/stack/process checks with a whole-file inverse.

These are source results. This package has not yet compiled or executed its new ELF and transfers no donor numerical qualification. Its typed domain remains finite contiguous Half/BFloat16 leaves and retained clone chains, ranks 5 through 64 and at most 256 leaf elements. Typed clone-of-view support remains a separate implementation.

The independently observed F64 singleton-gradient layout defect in common2712 is fixed by `f64_leaf_seed_layout_v1`. The combined source package composes that correction with this typed implementation and `f64_clone_autograd_v1`, then validates their complete shared call graph before runtime qualification.

```sh
python3 -I -S -B tools/current_runtime/typed_clone_common2712_v1/verify_source.py \
  --parent /absolute/common2712/aggregate.hepta \
  --output /fresh/typed-common-source-check

python3 -I -S -B tools/current_runtime/typed_clone_common2712_v1/build.py \
  --parent /absolute/common2712/aggregate.hepta \
  --source-only --output /fresh/typed-common-source-build
```
