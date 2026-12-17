# Legacy opcode 3 access to the F64 rank-N suffix graph

This producer adds the legacy tanh and sigmoid entry to the existing F64
rank 5..64 matmul unary suffix graph. All Tensor computation remains native HIA.
It preserves the entire original fallback of three dispatch functions.

The command argument route selects only opcode 3, wire position 2: position 1
is the scalar operation code. The unary route selects only operations 14 and 15
on the complete existing graph predicate. The shared result publisher selects
only opcode 3 and an already validated unary suffix result, then uses the
existing complete rank-N publisher. Every other command, operation, input and
result follows the entire previous body.

The complete original parser and parameterized unary functions remain unchanged.
Generic public_node, valid and publish_tensor rank checks remain unchanged.
Math kernels, graph predicates, Saved versions, backward, collection and physical
Owner audits remain unchanged. No arbitrary descriptor becomes publishable.

Two prior actual scopes are retained. The first 3240 source used the wrong wire
operand and its four legacy cases returned status 1. The second corrected the
operand, but the shared result publisher still sent opcode 3 to generic
publish_tensor, whose low-rank valid check returned status 7. Both dual cold
builds, complete original 16 observations and strict joins remain in their
separate failed-scope reports. Each retained six qualified chains; neither
closed the four legacy cases.

This 3241 source adds the missing bounded result publication route. Whole source
inverses, SSA, call arities and the complete dependency DAG are checked before
two independent native builds. Only new actual original 16 probes and a strict
join to the separately executed fixed-Torch reference can qualify this source.
Unary-before-matmul and matmul-before-matmul remain separate implementation work.
