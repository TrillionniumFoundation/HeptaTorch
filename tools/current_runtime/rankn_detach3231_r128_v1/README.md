# Rank-N detach on combined3227

This HIA successor admits opcode 19 for the complete existing F32/F64 rank 5..64 direct-leaf, plain-tensor and rank-N matmul-output family. Only command_argument and detach are wrapped, with their whole original bodies retained. Four functions are added; the other 3225 parent bodies are byte-identical. The read-only candidate closure uses complete existing predicates. The new make function allocates an independent geometry hold and calls the unchanged rankn_make_descriptor/bind_alias primitives to retain shared Storage and Version. The descriptor is self-based with no graph parent, view root or gradient binding. Existing requires_grad, backward, gradient assignment, GC and Owner audit bodies remain unchanged.

## Evidence boundary

The exact previous3227 image actually refused all eight rank5/rank64 x F32/F64 x leaf/matmul-output detach probes with status7, whole Owner rollback, continuing original backward and final eight-table cleanup. Its full 936041-byte report is SHA256 3f8989bc80f3761cf3f89ff44c404aeeb26c418362078a75e4da3e58c363b4d6, with raw streams retained under /data/heptatorch-rankn-detach-r128-v1/baseline-gap8-v1.

The new source gate actually completed exit0, PID3171261, 3.196845049 seconds, 378 stdout/0 stderr bytes, both EOF. All 3231 function envelopes/SSA structures, the complete call DAG/arities, unchanged externals and full parent inverse passed. The source is 10646267 bytes / 7af18e01b85497b4e5978126fdaab7769573c6c8c4abb9aae9e46ccff115ac6c. This source-only commit does not grant native numerical or lifetime qualification; those remain independent new scopes.

## Build

Use python3 -I -S -B compose.py --parent <exact3227 aggregate> --output <fresh directory>. The exact parent is 10640117 bytes / 629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39. build.py additionally takes --compiler and --linker and retains the complete original two-cold product/mode comparison, process receipts, input gates and 16 MiB linker bound. build-inverse.json recovers the whole previous builder. inputs-lock.json fixes all 18 producer and original portable-builder inputs.

Compiler SHA256: b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f. Linker SHA256: 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68. No previous runtime qualification is transferred. Other dtype/view/graph families and the full PyTorch rewrite are not claimed complete.
