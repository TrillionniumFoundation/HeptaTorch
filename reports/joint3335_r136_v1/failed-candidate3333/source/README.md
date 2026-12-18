# Joined private gradient versions and ScalarType diagnostics

This producer joins the exact 3,332-function private-gradient-version component with the complete current 3,324-function source and its diagnostic Owner helper. It reconstructs the shared 3,323-function predecessor from the complete current parent, applies the four full private replacements and nine new helpers, and reproduces the independent component byte for byte before appending the unchanged diagnostic helper. Both whole-parent inverses are checked.

The only changed current functions are ranknf64partial_apply, ranknf64partial_execute, ranknf64partial_matmul and ranknf64partial_unary. All other 3,320 current function bodies remain exact. All 3,333 SSA bodies, the complete call graph, external dependencies and protected dispatcher/math/Saved functions are checked. The actual Owner support file remains pinned to 7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806 by the separate native builder.

The private work area tracks whether the first gradient buffer owns exclusive storage. Exclusive accumulation updates its real VersionCounter; aliased first buffers use a new sum and a new VersionCounter. Matmul view/reduction routes and final leaf layout are handled by the independent component's complete HIA functions. No expected Torch field is changed.

Run compose.py with --parent pointing to the exact 3324 source and a fresh --output directory. The source package includes the entire component delta, inverse, source admission and fixed-Torch semantics record. The paired native controller uses the unchanged dense partition implementation and original compiler/linker, stack, object, process and output-completion gates.

Source admission and cold-build identity are separate from numerical qualification. The original 20 shared/late-version, eight held-root and sixteen retained-root cases, the full 4608 ScalarType matrix and the remaining canonical successor gates must run against the final joined executable. A passing frozen cohort does not qualify every graph admitted by the implementation or the complete PyTorch rewrite.
