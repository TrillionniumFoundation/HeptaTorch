# F32 nonleaf operation order: exact3335 and fixed upstream source

The full fixed upstream `BinaryOpsKernel.cpp` was read at both the installed wheel commit and the declared upstream commit; all 57,901 bytes are identical. F32 sigmoid backward evaluates `(gradient * (1-output)) * output` in both scalar and Vectorized callbacks. The old exact3335 `back_unary` evaluates `(gradient * output) * (1-output)` instead. These expressions have different intermediate F32 rounding and must not be treated as interchangeable. Tanh backward is `gradient * (1-output*output)` in both callbacks.

The complete AVX2/AVX512 vector headers use explicit multiply and subtract intrinsics. `Loops.h` sends contiguous operands, or one broadcast scalar, to a loop processing two vectors at a time; the remainder and general strided paths use scalar callbacks. This is source evidence, not a claim about the fixed wheel's generated machine instructions or numerical observations.

Forward sigmoid in the official scalar source is `1/(1+exp(-x))`; the old HIA helper uses a distinct algebraic form for negative values. The new implementation must retain actual fixed-Torch observations when choosing a word helper. Existing forward or low-rank qualification does not transfer automatically to new high-rank nonleaf operations. No runtime was run by this source audit.
