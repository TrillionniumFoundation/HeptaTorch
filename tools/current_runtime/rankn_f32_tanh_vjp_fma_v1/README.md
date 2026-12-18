# F32 tanh VJP fused derivative successor

This source changes only the complete `ranknf32nonleafmath_vjp_word` function in the exact 3395 parent. The tanh derivative becomes the existing software `fmaf(-y,y,1)`, followed by the unchanged separate `mulf(gradient,derivative)`. The entire sigmoid block and every other function remain byte-identical. The complete old body and whole parent inverse are preserved.

The fixed original16 execution had four failing cases and 24 differing fields. Exact dyadic arithmetic reproduces all original native gradients with the old sequence and predicts all original Torch gradients with the fused derivative. Those are diagnostic observations, not new runtime qualification. The original comparator, all 192 snapshots and all 14 fields remain required on a fresh candidate image.

The source gate reads the entire fixed parent and its original 372997-byte proof, every original input and ancestor, all current source files, and the complete existing `fmaf` closure. It executes the original complete SSA, call ABI/DAG, strict parser, route and readonly checks, retains the 2047-slot ceiling, and requires eight actual corruptions to fail. No original checker is edited.
