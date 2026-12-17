# Outer-vector NaN order on exact 2824

This candidate adds the missing distinction between the 32-column outer
vector groups, the following 8-column vector rows, and the final scalar
columns in the fixed AVX2 Half/BFloat16 sum route.

The motivating original special-value case is
d5-p1-e17-t17-offset_contiguous-nan_payload. On the preserved 2824
executable, its first leaf gradient was 7e01 in every active position.
The pinned Torch reference produced fe02 in the first 16 active
positions and 7e01 in the last position.

## Source changes

The exact parent is the complete 2824 source
8471744ca445dc0f031986c80623ec244b1c4b0d7279362ba2d198d4cf9512ae.
Three production bodies change:

- typedseed2815_previous_sum_axis
- typedseed2815_route
- inlinezero2794_sum_axis

All three original bodies remain as complete outernan2824_previous_
aliases. Three new numerical helpers derive reversibly from the original
row/cascade bodies:

- outernan2824_vector_row: the first partial merge gives partial 1
  the first-operand NaN priority; the other merges retain their order.
- outernan2824_cascade_first: the first final level merge gives level 1
  the first-operand priority.
- outernan2824_cascade_last: the highest-level carry gives the incoming
  level 2 the first-operand priority for the fourth vector in a 32-column
  group.

The scalar and inner-vector routes retain their complete original bodies.
The finite addition tree, loads, final casts, geometry admission, Owner
predicates, and tensor lifecycle are unchanged. In particular,
typedseed2815_input_geometry remains the exact parent body.

The composer verifies the full parent byte inverse, every unchanged
function, each helper inverse, the entire non-function envelope, all SSA
and block arities, and the acyclic call graph.

## Reference and execution

The algorithm and routing were checked against the exact upstream
aten/src/ATen/native/cpu/SumKernel.cpp at Torch commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Operand priority was also
checked against the AVX2 specialization in the fully hashed pinned
libtorch_cpu.so (afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170).

Two fresh fixed-Torch diagnostic populations contain 1,642 Half cases and
52,432 output words. They cover extents 17, 65, 69, 257, 4097, and 8192,
and vector/scalar tail boundaries. Their complete recorded output bits
match the symbolic operand-priority model. These diagnostics execute
Torch and do not add HIA numerical qualification.

The actual cold candidate contains 2,830 functions, 54 freshly compiled
objects, 55 native compile/link processes, 14 original build inputs, and
three outer build processes. The source and executable identities are in
source-pins.json.

The unchanged original 48-case Half/BFloat16 special-value fixture passed
on that exact new executable: 144 backwards, 2,064 frames, 7,632 complete
Owner observations, and 5,301,398,016 logical Owner bytes. The complete
original artifact reader and parent source inverse run before/after the
gate, with every original build and gate input unchanged. Retained
gradients, held values, versions, clear, release, rollback, and EOF
assertions remain intact.

The fresh Torch diagnostics verify the three actual loaded wheel members
before/after execution. They do not claim the separate complete 17,467-file
private environment qualification. The original 96-case view gate is not
replaced by this 48-case gate, and no ancestor numerical qualification is
transferred to this executable.

## Preserved first attempt

The first source-only candidate passed function checks but the fixed
partition parser rejected added blank lines between top-level functions.
That complete failed attempt and its exact producer are preserved in the
cold archive. The successful second producer removes those blank lines
and verifies the full top-level non-function envelope. The parser and
numeric assertions were unchanged.

Complete cold, special48, and reference-diagnostic raw archives are saved
separately in Library; the adjacent published reports contain their
receipts, exact SHA-256 values, and complete readback results.
