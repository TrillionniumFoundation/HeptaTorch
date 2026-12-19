# Dedicated MSE gradient contribution hooks

This package replaces exactly two internal dispatch functions for MSE graph kinds 63280, 63281 and 63282: gradient_direct and incoming_describe. Each original function remains as a complete private alias with only its declaration renamed. All other parent bodies are unchanged.

## Direct first writes

For the new kinds, gradient_direct verifies that the requested parent is one of the actual two graph parents, that its rank is at most four, and that its logical element count equals the complete broadcast element count computed through the existing bshape and mse3608_shape_count. It then calls the entire existing dview_input_maybe_overlap and enables direct first writes only when that predicate reports no possible overlap.

The original per-element first-write flags are allocated and consumed by the unchanged gradient_prepare and incoming_gadd. The hook does not write gradient data or Version counters. A parent requiring broadcast reduction keeps the original additive scratch path. Other graph kinds delegate to the complete original gradient_direct.

## Owned contribution layout

The incoming_describe wrapper first calls the complete original function and propagates failure. For a new MSE kind, it validates edge 0 or 1 against the actual graph parent, marks the contribution as owned kind 2, and preserves the existing contiguous work layout for a nondense parent. For a dense parent it copies the parent's strides into the original four-word work layout. Only a size-one axis with stride zero is normalized to one, as required by the unchanged incoming_obeys_contract.

These are work-record writes. The original incoming_construct, incoming_bind, gradient_accumulate and incoming_adopt_gradient still create, retain and release the actual Storage and Version objects. No descriptor Version is reset, and no observed value is overridden.

The layout rule follows the original contract: for a dense parent all nonsingleton strides must match, and singleton contribution strides must be nonzero; for a nondense parent the contribution must be contiguous. This source argument does not replace actual native lifetime and numerical checks.

## Full source gate

The actual parent is the valid 3,617-function source, 11,670,633 bytes, SHA-256 e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707. The earlier parent with an additional top-level blank line is not accepted by this package.

compose.py locks the entire parent and every producer file, verifies 28 complete semantic dependency bodies, reproduces the generated four-function kernel, and restores both original functions and the entire source by exact inverse. It runs the original strict parser, complete per-function checks, call ABI and DAG check and the original SSA ceiling. Five corruptions must be rejected.

The actual source-only run passed with 3,619 functions, 3,615 original functions unchanged, and maximum SSA slot 1,504. The candidate is 11,677,305 bytes, SHA-256 e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195.

## Integration

emit.generate accepts exactly the two complete original bodies as a dictionary keyed by gradient_direct and incoming_describe. It returns a four-function HIA package plus both complete declaration inverses. Replace the two public bodies and append their two private aliases, then run the integrating producer's complete source gate.

This package does not change mse3608_backward, record_body, public dispatch, graph edge counting, Saved checks, or release code. The caller remains responsible for routing contributions to the correct edge slots when input and target are the same node. The existing incoming_gadd_first and incoming_gadd_second provide that distinction.

No Torch reference, native compilation, native execution, numerical qualification or new resource admission was performed by this package. The original MSE192 failure remains unchanged.

