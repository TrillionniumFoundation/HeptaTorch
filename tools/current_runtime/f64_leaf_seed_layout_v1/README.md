# Direct F64 seed layout correction, common2713

This source-only successor addresses the singleton-stride mismatch observed in hosted run 49971566947 on exact common2712. The actual leaf shape was [1, 2] with strides [0, 1]. The first native gradient had strides [2, 1]; the complete actual Torch reference had [0, 1]. Both gradient values and Version 1 agreed. Five other failures in that run arose from the test model conflating logical Storage bytes and aligned allocation capacity; those require a separate observer correction. The original failures remain failures.

The fixed parent is 5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026 (8,929,615 bytes, 2,712 functions). The successor is 450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8 (8,935,404 bytes, 2,713 functions). Only f64ad_seed is replaced; its entire original body remains under f64seedlayout_original_seed with a declaration-only inverse.

The wrapper captures the previous private gradient index/incarnation and descriptor counter, then executes the whole old seed, including its existing Version behavior. It changes strides only when the prior binding is absent, the target is a direct leaf, and the original non-overlapping-dense classifier succeeds. It requires the returned contribution to be exactly the next newly allocated descriptor, the descriptor counter to advance once, and the leaf binding to remain absent. It checks the complete shape and every size-greater-than-one stride before writing any stride. The second pass copies all target strides, so only zero/singleton axes can differ and no existing logical value changes its physical address.

The seed has one original caller: f64ad_backward. This caller passes the returned contribution unchanged to f64ad_accumulate; its absent-binding branch invokes f64ad_assign on that same descriptor. The complete bodies of this assignment path, descriptor allocation, empty_like, and the old pointwise layout routine are pinned and unchanged. A new binding does not yet exist inside seed. Existing-gradient accumulation bypasses the new layout writes entirely.

compose.py restores every parent byte, locks all 50 transitive callees, preserves every dispatcher and read-only closure, and rejects five actual source corruptions. The real HIA parser accepted both complete replacement/alias functions with dependency signatures. Signature stubs are used only for parser validation. build.py preserves the complete original cold driver through a whole-file inverse.

No successor native compilation, Torch run, numerical result, or global PyTorch completion is claimed here. Native ten-layout and complete raw Owner replay qualification must run on the actual successor image with the independently corrected capacity model. The prior parser harness string/bytes error was retained separately and did not alter production source.

```sh
python3 -I -S -B tools/current_runtime/f64_leaf_seed_layout_v1/compose.py \
  --parent /absolute/common2712/aggregate.hepta \
  --output /fresh/common2713-source
```
