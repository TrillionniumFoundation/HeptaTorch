# Native clone-chain2667 candidate

This source extends the exact frozen common2662 image with native F32 clone ancestry and retained gradients. Source `5462728450f13f7a12ba596a58953d9367985d9140b337f3479c39998ac1cc13`; paired ELF `8d99b7f2af3e34e7ec06b24b82bbff5f7e966a38530d6af5c989c0ee8f524925`.

Only four old functions change: clone structural admission, source admission, retained-clone target admission, and clone backward. Four complete old functions remain under exact aliases and one specialized core is added. The whole original2662 source is recovered byte for byte; every other2658 old function is unchanged. Existing dtype, shape, finite-seed, Storage, Version, incarnation, leaf-only edge counter, and whole incoming-edge census checks stay. Structural admission remains read-only.

Successful backward traverses every native clone ancestor, captures each enabled retained gradient once, and accumulates at the leaf once. A bounded AsStrided prefix uses the existing native retained-view contribution machinery after native canonical seed allocation/copy. No host Tensor arithmetic, new descriptor words, or opcode changes are introduced. Clone60020 and retained60025 remain explicit. The existing bounded F32/rank-N leaf/view limits remain; create_graph is unsupported.

The actual paired cold builds passed with51 compilation units and160 complete products each, all products byte-identical. The full independent reader regenerated this extension and the complete20-stage parent source, and checked2304 complete files,18 original reports,320 native products,104 native compiler/link processes and4 coordinators. Build/source proof does not confer numerical qualification. New clone-chain differentials and the old direct-leaf720 regression must use this exact image; no earlier image PASS transfers.

The fixed original common2662 image is unchanged. Full PyTorch rewrite status remains HOLD.
