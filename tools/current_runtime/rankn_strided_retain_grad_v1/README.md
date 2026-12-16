# Native retained gradients for bounded chained AsStrided

This additive extension specializes the exact frozen2448 runtime. It introduces
opcode60018 and real F32 native retained nonleaf gradient allocation, copying,
accumulation, getter/clear operations, and lifetime handling. The reference
population was frozen independently before native comparison.

## Current execution status

The first2478 candidate passed complete2448 source inversion and two fresh
native cold builds. All142 products in each45-unit build are byte-identical.

- Parent source:7753187 bytes,
  d7665cd46ac8cc62f1296e0647e5306de8dae781e3d9331dae49e6fa0effc0fb.
- Candidate source:7828961 bytes,
  bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7.
- Native ELF:6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d.
- The1908 fresh actual Torch constructions and7632 backwards all succeeded.
  Complete reference replay and before/after private installation custody passed.
- Full1908 native comparison, complete raw replay, negative controls, and inherited
  numerical populations remain separate qualification gates. A cold build alone
  does not qualify these semantics.

The initial recheck profile intentionally admits provided_exact_2448. Historical
default reconstruction requires a separate complete reader profile; this package
does not transfer the provided-parent result to that route.

## Contract

The new endpoint accepts the bounded F32 rank5..64 graph already represented by
60017: one contiguous differentiable leaf with at most256 logical elements,
at most8 AsStrided edges, intermediate views with at most256 elements, and a
final view with at most4096 elements. Nonnegative strided, overlapping, zero
stride, empty, offset and holes geometry retains the original60017 validation
and native overlap/multiplicity mathematics. Backward accepts finite explicit
F32 seeds. create_graph is unsupported.

The wire request is eight little-endian u64 words:
(60018,1,action,target,arg4,arg5,0,0).

| Action | Meaning |
| --- | --- |
| 1 | Create an AsStrided AD view using the existing full geometry payload |
| 2 | Backward with explicit seed handle and retain_graph boolean |
| 3 | Read a nullable leaf or retained nonleaf gradient handle |
| 4 | Assign gradient None to a leaf or nonleaf |
| 5 | Read complete Tensor metadata |
| 6 | Read Tensor values |
| 7 | Release one public handle reference |
| 8 | Enable retain_grad; repeated calls and leaf calls are no-ops |
| 9 | Read retains_grad |

Actions other than1 and2 require arg4=arg5=0. Invalid headers are rejected before
handle lookup. Successful action8 returns the existing internal acknowledgement1;
no Python return-value compatibility is inferred from that acknowledgement.

Retained gradients use the established Tensor-row flag, not an extra descriptor
word. The first incoming gradient is copied into a new contiguous F32 Tensor.
Each later incoming gradient creates a fresh native out-of-place sum, leaving any
previously published gradient Tensor unchanged. New retained gradient Version is0.
Only graph nodes actually visited by backward capture incoming gradients.
Shared-Version history rebasing can bypass intermediates, which consequently do
not receive a fabricated gradient.

A replacement gradient is retained before changing the binding, and the old
binding is then released. Releasing the final public view reference clears its
retained gradient ownership and retention bit. A view still owned by another
graph edge retains its complete geometry and graph lifetime. Every mutation is
subject to the existing complete frame transaction and Owner rollback mechanism.

## Additive source proof and existing endpoints

Thirty new HIA functions produce2478 total functions. Exactly nine inherited
entry wrappers change: strided60015_node_valid, tensor_row_release,
dtype_original_graph_node_release,
u1542_rankn_adview_or_original_descriptor_valid, command,
strided60015_backward, stridedchain2409_backward,
stridedlayout60017_backward, and strided60015_drop.
Every complete previous body is preserved under an exact alias. The remaining
2439 inherited functions retain all original bytes. Composition restores the
entire original2448 source byte for byte, checks every generated body and direct
callee, and binds all transitive dependency identities.

The old60015 and60016 retained-backward paths refuse explicitly rather than
silently ignoring retention. Unretained calls retain their complete previous
mathematical path. 60017 delegates retained chains to the extended backward.
Original leaf gradient layout/accumulation, input overlap normalization, graph
incoming-reference census, and ordered destruction helpers remain intact.
Existing endpoint and lifecycle regressions must execute on this new image;
previous qualification is not transferred.

The implementation is native HIA. Python emits and verifies source, transports
literal requests, decodes complete observed bytes, or invokes real Torch; it does
not calculate expected Tensor or gradient values.
