# Chained AsStrided layouts, native opcode60017

This independent source package extends the exact frozen2414 HIA image with 22 functions, producing2436 functions. It is an implementation candidate. Composition and paired cold builds have separate records; neither transfers ancestor numerical qualification.

## Native contract

Eight little-endian words:
`(60017, 1, action, handle, argument4, argument5, 0, 0)`.

All Tensor data, graph updates, reductions, scatter, overlap normalization, gradient accumulation and ownership execute inside the HIA machine image. Python emits source, verifies identities and transports bytes.

- F32 (dtype0), rank5 through64.
- The true root is a contiguous leaf with at most256 logical elements. Valid Storage offsets, padding and singleton strides retain the existing2398 layout contract.
- Intermediate inputs may have valid nonnegative strides, including overlap, zero strides, gaps and empty dimensions, with at most256 logical elements.
- A final view has at most4096 logical elements. The active chain has at most8 AsStrided graph edges.
- Retained nonleaf gradients, create_graph and arbitrary other graph operators remain unsupported.

Action1 creates a real differentiable view. Argument4 is the original complete geometry payload and argument5 its byte length: dtype, rank, absolute Storage offset, Storage element extent, all sizes, then all strides. Geometry validation, Storage/Version aliasing and true-root retention remain inherited. The immediate autograd parent is a separate genuine graph edge.

Action2 performs backward with a finite F32 contiguous seed of the same logical shape; argument4 is the seed handle and argument5 retain_graph (0 or1). Actions3/4 retrieve/clear the root leaf gradient. Actions5/6 read metadata/logical bytes. Action7 drops the public Tensor handle. Original header, stale-handle, transaction and ownership rules remain.

The old60015/60016 endpoint-specific constructors, view/chain guards and numerical functions remain byte-identical. The new endpoint has its own graph arithmetic. Five shared functions are wrapped: strided60015_node_valid, tensor_row_release, dtype_original_graph_node_release, u1542_rankn_adview_or_original_descriptor_valid and command. Each complete old body is retained under an exact alias. The added common node/descriptor/release fallbacks admit the new chain shape; cross-endpoint behavior still requires actual qualification.

## Native mathematics and lifecycle

Each unmodified graph edge gets a separate native contribution. The incoming strided gradient is gathered into the existing reduction scratch. Existing output zero-stride reduction and scatter instructions remain. If the immediate input may overlap, a native F32 count buffer accumulates every logical occurrence of each Storage position, then native division normalizes scattered values. Holes, offsets and multiplicities follow the pinned Torch algorithm.

After a shared Version change, pure AsStrided geometry history can refresh. The complete chain is validated, a new root graph edge retained, the immediate parent switched, then the old edge released through the existing queue. True-root Storage/Version ownership is separate. Existing exact incoming-reference census and ordered destruction remain intact.

All allocation and edge changes remain inside whole-frame transactions. Dedicated resource execution is still required for new OOM qualification.

## Source and evidence

Parent:7545176 bytes, SHA256
`140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7`.

The complete parent contains no opcode60017. Composition restores every parent byte and checks every native callee, block and reachable edge with unchanged external dependencies. The checked kernels must exactly equal fresh emitter output.

All1692 recipes and actual Torch collection were fixed before candidate comparison. Real Torch completed1692 constructions and6768 backward calls. The complete frozen old2414 baseline recorded1560 construction refusals;132 cases ran all backward calls,66 agreeing and66 shared-Version cases showing differences. These original failures and full pure readback remain preserved and OPEN.

Build using `build.py --parent EXACT2414 --compiler FIXED_COMPILER --linker-image16 FIXED_IMAGE16 --output NEW`. Without --parent the complete fixed ancestor chain is rebuilt, additionally requiring --linker. The complete reader takes --build-report, --source-sha256, --native-sha256 and --output. It verifies both44-unit builds,139 products each,90 native process records and the full source inverse; reconstructed parents are checked recursively.

Numerical, lifetime, rollback and pure-reader qualification is recorded only after actual execution. Full PyTorch coverage is not claimed.
