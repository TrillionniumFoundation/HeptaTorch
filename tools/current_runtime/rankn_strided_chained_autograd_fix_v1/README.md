# Bounded chained AsStrided graph lifetime repair candidate

This independent candidate derives from the complete frozen 2409 source. It
preserves the 2409 second-edge failure, 2411 premature Tensor-row release, and
2412 final-release admission failure with their native diagnostic records.
The new image is not numerically qualified until its own complete gates run.

## Incoming references and private Tensor rows

Byte offset 88 is a leaf-gradient reference counter. The original
history_original_record increments it only for a parent with operation zero.
record_body retains every graph parent through node_retain, which increments
byte offset 208. A nonleaf view therefore requires offset 88 to stay zero and
offset 208 to equal its retained incoming graph edges.

The HIA incoming_valid function scans descriptor indices 1 through the exclusive
next-node boundary at state byte 8. It selects live descriptors (304 == 1) with
requires_grad (32 == 1), then uses the unchanged gradient_parent_count and
graph_parent_at enumeration. Every matching retained edge is counted, including
duplicate edges and disabled derivative edges. Exact equality with offset 208
is required. The complete view validator retains the zero constraints on
offsets 400 and 600 and all geometry, root identity, Storage and Version checks.

Only a completely validated F32 high-rank view with positive incoming references
keeps its Tensor row after public-handle release. Other objects and the
existing 217/220 families use the complete original row-release function.
A failed chain validation never claims that retaining a row succeeded.

## Destruction while parent edges are live

The original F32 graph destructor releases parent edges before its Tensor row.
That order makes the complete new chain reference census inconsistent during
row admission. Only a completely validated new chain of depth greater than one
is routed to the existing tb221_graph_node_release_ordered function. Its entire
body is unchanged: it releases the Tensor row before the parent edges, then
clears the graph node before processing queued parents. The unchanged outer
graph_node_release still handles masks and history bookkeeping.

The original descriptor admission runs first. Only its failure may use the
complete new chain validator, with depth greater than one, before accepting a
new chained row. The full previous descriptor and destructor functions remain
under exact aliases. Old leaf and direct-view admission stay on their previous
paths. No geometry ownership or release predicate is removed.

Five actual HIA functions produce 2414 aggregate functions. Four previous
functions are wrapped with their entire originals recoverable under aliases;
the other 2405 parent functions and all gradient arithmetic remain unchanged.
Composition verifies the entire parent inverse, all transitive native
dependencies, and that chain validation cannot recurse into destruction.

## Numerical and lifetime qualification

The fixed actual Torch population is unchanged: 1032 F32 cases, ranks 5..64,
contiguous roots and intermediate views, arbitrary nonnegative final strides,
depth 2..8, and four backward calls with the original gradient clear. The
original 2260 direct-view cases must also execute on this new image. Python
only emits HIA, transports commands and compares captured bytes; it performs
no Tensor arithmetic or gradient calculation.

Retained nonleaf gradients, overlapping intermediate inputs, higher-order
gradients and general graph interoperability remain outside this bounded
contract. Paired compilation alone is not numerical qualification.

## Parent identity metadata

The earlier candidate03 emitter reused its Python input variable name for an
SSA edge name. Its emission report therefore contained an incorrect short
parent identity, although composition independently verified the entire true
parent inverse and generated the intended HIA bytes. That candidate and all
of its build and execution records are preserved. The corrected emitter uses
parent_raw, and composition explicitly checks the full emission parent identity.
The correction must leave every generated kernel and aggregate source byte
unchanged; the independent correction receipt and cold builds record that
comparison. It does not replace any original numerical or lifecycle evidence.
