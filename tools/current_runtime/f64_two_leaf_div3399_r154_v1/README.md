# F64 two-leaf true division, source3399

This independent HIA candidate adds true division for the same existing F64 two-leaf admission domain used by the qualified binary-AD implementation: both operands are gradient-requiring leaves, their shapes match, and all original dtype, leaf, descriptor and geometry predicates pass. The existing bounds remain rank at most 4 and at most 256 logical elements. All cases outside this added route keep the previous complete route.

## HIA change

Four existing function bodies change: `binary`, `f64binaryad_node_valid`, `f64binaryad_saved_check`, and `f64binaryad_backward`. One helper, `f64divad_divide_tensor`, is derived from the complete original `half_div_tensor`, retaining its allocation, layout, dtype promotion, element computation and failure checks. Its private gradient-flag admission accepts the already validated leaf operands while allocating ordinary non-gradient temporaries. No gradient metadata is manually repaired.

The backward operations preserve the order in the exact existing fixed215 PyTorch source at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`: the left contribution is `grad / other`; the right contribution is `(-grad) * ((self / other) / other)`. Existing graph recording already saves both inputs for this operation when both require gradients. The new admission, saved-value validation and release route bind those complete original Saved/Version checks. Shared-parent accumulation reuses the original computed-gradient two-edge path.

Every other one of the 3,394 parent functions remains byte-identical. The complete inverse reconstructs the entire 11,133,315-byte 8773 parent, not just changed snippets. No primitive opcode, owner builder, compiler, linker, observer, default runtime or accepted counter changes.

## Actual source and cold results

The entire source passes all 3,399 original SSA checks, the original call ABI and DAG checks, the native SSA bound and the complete standalone parser. Its exact census is 37,105 blocks and 157,149 instructions; the maximum SSA slot remains 1,504.

The new source is 11,141,987 bytes, SHA-256 `41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c`.

Two fresh local cold builds completed with exit code 0 under the original process, object, link, stack, input-reread and EOF assertions. Both builds contain 29 units. All 94 complete product byte identities and modes are identical. The resulting native image is 12,550,144 bytes, SHA-256 `262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3`.

The compiler remains 729,088 bytes / `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker remains 450,560 bytes / `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. All eight builder inputs remain unchanged. Complete native-block and source-admission-reader inverses preserve the original cold predicates.

## Complete artifacts

`reports/f64_two_leaf_div3399_r154_v1/source/` contains the full source admission, every complete changed body and inverse, the full 3,399-function provenance table, and the entire deterministic gzip/base64 source archive. Decompressing `aggregate.hepta.gz.b64` must reproduce the source identity above.

`reports/f64_two_leaf_div3399_r154_v1/cold/local/` contains all 27 original JSON and stream artifacts from the completed cold build, including both complete build reports, both 94-product inventories, all request/runner/terminal records and full child stdout/stderr. It also retains the exact local invocation and complete execution-tool outputs. The complete index records every packaged Git blob and SHA-256.

The source and cold configurations retain their actual execution paths and identities; they are evidence of the recorded execution. New executions require a separate configuration with new output roots and corresponding complete path/identity binding. The exact programs, original helper modules, builder inputs, prior controllers, locks and inverse records are included here.

## Qualification boundary

This checkpoint contains actual source admission and actual paired compilation. It does not contain a successful native division application test or a new PyTorch division reference execution. Independent remote cold reproduction and full original-observer/fixed215 numerical, gradient, Saved/Version and lifecycle validation remain pending. The completed 8773/feed subtraction and a38/37a qualifications stay with their original images.
