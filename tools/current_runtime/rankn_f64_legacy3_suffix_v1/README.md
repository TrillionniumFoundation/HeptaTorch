# Legacy opcode 3 access to the F64 rank-N suffix graph

This candidate reuses the complete already implemented high-rank matmul unary
suffix graph. It adds the same tanh and sigmoid computation through the legacy
opcode 3 entry. The command argument wrapper accepts only opcode 3's second
wire operand, the tensor handle; its first operand is the scalar operation code.
The complete existing F64 suffix graph must admit that tensor. The unary
wrapper accepts only operations 14 and 15 on that graph. Every other route keeps
the entire prior function as its fallback.

The existing parser, parameter decoding, response writer, public lookup, general
rank checks, math kernels, Saved handling, backward computation, ownership audits,
and collection routines are unchanged. No high-rank input is admitted by changing
the generic public_node or valid functions.

The producer checks every input, SSA block, call arity, dependency cycle and
complete parent inverse. The paired builder recompiles every unit twice and
compares all products. Source admission does not establish runtime or numerical
qualification. The complete original 16 probes and independently executed
fixed-Torch reference remain the acceptance evidence. Unary-before-matmul and
matmul-before-matmul are separate implementation work.

Version 2 corrects the wire operand position after the first actual 16-case run
retained six qualified chains and rejected all four legacy-entry chains with
status 1. That original source, both cold images, observations and strict join
remain preserved under desktop-r126-v1-failed-legacy-route. No qualification is
transferred from that failed route to this source version.
