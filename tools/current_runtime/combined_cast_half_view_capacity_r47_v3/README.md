# Exact source capacity projection, R47 V3

This sibling entry follows the published V2 saved-axis projection and preserves its actual source-only failure. V2 reached the original builder with 258 signatures in `f32_f64_fill_joint_partition_r40_v1_extra_1` and 257 in `f64_bcast_union_r38_v1`; the original limit remains 256.

The new transformation moves three existing complete functions into their existing callers' units. It preserves every byte of each definition and the entire aggregate runtime.

| Complete function | From | To |
|---|---|---|
| resize_inplace_shape_matches_v1 | extra1 | resize_inplace_storage_v1 |
| resize_inplace_partial_shape_v1 | extra1 | resize_inplace_storage_v1 |
| r41_rankn_first_add | f64_bcast_union_r38_v1 | scan3920v1_10 |

The four complete unit preimages, exact offset edits, complete inverses, all 64 recorded V2 metric rows, full caller inventory, and existing external ABIs are checked. The source units become 256, 256, 41, and 95 signatures respectively. These are constructed source-text results, not a new parser or compiler success. The entry requires unchanged core module dependency sets and unchanged declared support-callee sets, then executes the original 18,797-byte builder's complete source gate.

## Run

Use the exact command in DECLARED_CLI.json with a fresh output directory. Its budget is 180 seconds and 2 GiB. The CDE input is the recovered 822e `candidate` directory; the half input is the frozen half18 `assembly` directory. All 82 source files and both 14-file clients are verified. The optional unified-client selector retains its original fixed endpoint.

The original 28,272-byte helper and the published V2 entry remain unchanged. Later frontend, BF16-fill, format, complex, and generic-fill entries retain their own identities and gates. No test population, resource limit, numerical body, ABI, or native result is replaced.

Outputs retain the existing candidate/index/report schema, with an additional `capacity_projection_v3` fact and a complete operation-based four-unit inverse in the existing two-parent source proof.

The later generic-fill resize body has a source-text forecast of 46 signatures and 588 instructions after this relocation. That forecast does not establish its complete source gate, dependency graph, object sizes, or native image size. Those checks must run on the resulting cumulative source.

No Python entry, HIA parser, cold build, native execution, or Torch qualification was executed while constructing this package. The 16 MiB image limit and all other original limits remain unchanged.
