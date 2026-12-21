# F64 post-scan backward component

This source component repairs the admitted cumsum path through the earlier unary backward loop. Its function component replaces `f64clonejoin_previous_backward` and moves the complete unchanged `cumsumad_f64_v1_pullback` from tensor unit53 to unit49. It adds no functions and preserves the parent ABI population.

`functions/f64clonejoin_previous_backward.hia` contains a complete function body; it is not a standalone program. `derive.js` reconstructs the author provisional units by preserving existing imports and appending required imports. Root's canonical source constructor sorts the complete import set. Every complete imported header, function body, ABI, definition order and export order is equal between these layouts.

The canonical physical unit map is `../main3908_unified_f64_postscan_v1/source-candidate-interface.json`. It binds the original 62 complete units, the corrected complete unit49 and unit53, and the exact 3,963-function aggregate order. The candidate retains 3,991 native functions and 3,974 exports across 64 units. Root checked the entire main and Owner-probe graphs, compiler source bounds, complete parent inverse, and the two affected function bodies' SSA.

Evidence is stored under `continuation/f64_postscan_v1/`. The author and independent peer's finite NON_NATIVE models are explicitly separate from actual native execution. The public Runtime remains bound to its earlier source until the combined post-scan and MSE source/native/public contract update and actual qualification gates complete. This component itself grants no compiler, native-image, Torch-reference, or whole-PyTorch acceptance.
