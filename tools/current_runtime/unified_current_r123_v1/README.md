# Unified HIA source assembly, r123

This source assembler combines the high rank matmul autograd implementation, elementary-operation matmul inputs, public computed-clone backward routing, and F64 no-grad fill admission. Each component is reproduced from its complete pinned source. Ordered components are compared with their own exact predecessor; the final source preserves the disjoint function changes and can be inverted to the complete registered3128 parent.

Run `python3 -I -S -B tools/current_runtime/unified_current_r123_v1/compose.py --output /absolute/fresh-directory` from a complete repository checkout. The default command reconstructs the canonical parent from its original source stages. `--parent` additionally accepts the exact pinned aggregate for an independently supplied parent.

The paired native builder uses the same source gate. Run `python3 -I -S -B tools/current_runtime/unified_current_r123_v1/build.py --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session --output /absolute/fresh-directory`. Both native tools are pinned, both builds start without reused objects, and every source, object, tool, link request, image, and file mode is compared.

The source at this checkpoint contains 3,203 functions with 16 original bodies changed and 75 added. Those counts identify the source. They do not measure PyTorch API coverage. Both the default checkout path and exact-parent path reproduced the same complete source and passed the full SSA, call-arity, dependency, parser, and source-inverse gates.

The rankn component captured here is v2. Its subsequent tests identified a low-rank F32 input lifetime case, live-graph descriptor audit handling, and forward signed-zero behavior for K=1 that are being corrected in its successor. This assembly therefore has source-stage validation only; the next runtime qualification will use the corrected rankn component and independent numerical and lifetime regressions.
