# Common typed AD-view runtime

This component imports the complete strict Half/BFloat16 differentiable-view implementation from closure1542 into the fixed common1952 runtime. Opcode211 avoids the float-line opcode165 collision. The resulting HIA source contains1972 functions:17 original implementation bodies are reversibly renamed, three integration helpers are added, and10 existing functions are changed under complete before-context checks. All1942 other inherited bodies remain byte-identical. The source inverse restores the complete1952 parent and independently reconstructs the original1542 source.

The original strict leaf-view scope concerns cases36–39 of the complete48-case fill reference population, including rank5/rank64, shared Storage/Version, real history/base holds, no-grad mutation, late failure rollback and both public-release orders. Typed numerical backward, nested/nonleaf bases, general autograd and whole PyTorch compatibility remain open.

## Build

Use the pinned original HIA compiler and32MiB native linker. Supply a complete actually built1952 directory, including its source ancestry and build receipts:

```sh
python3 -I -S -B tools/current_runtime/rankn_adview_common_v1/build.py \
  --parent /absolute/current1952/combined/native/runtime.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output /fresh/common1972
```

Every application object is freshly compiled. Build-only status never grants numerical qualification. The first local source/cold-build and scalar/flip runs completed before an executor reset; their raw archives were lost. This recovered tree requires its own complete build and runtime qualification. No lost archive is represented as available evidence. The full-contract counters remain unchanged.
