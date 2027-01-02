# F32 rank-N tracked mean candidate cc75

This delivery preserves the frozen forward-only 4dcf parent and adds a separate version-4 tracked all-elements mean path for F32 rank 5 through 64, count at most 262144. It does not claim native or numerical acceptance.

## Observed source results
The initial SOURCE job 1a2d746ec13-2493-2965 failed on the generator's incorrect global-provider census. The parent has 4740 core runtime definitions and 30 additional module-local startup/private definitions. The second SOURCE job 1a2d74a39d4-2493-2992 failed the original unit instruction cap. Both complete errors, requests and terminals are preserved.
The independent corrected job 1a2d74fe1f4-2493-29cf passed the complete 113-file and original 64-unit SOURCE gate, with 4750 core definitions, 45989 blocks, 218546 instructions, 4780 total unit definitions and 28190 imported call occurrences. Its recorded CPU was 1.913607745 seconds and wall time 1.9892122560122516 seconds under the original 10/15/20-second, 256 MiB, nice19 bounds.

## Exact implementation scope
Three complete original HIA bodies change: command, backward_command, and native_f32_owned_graph_query_r46_v1. Ten private helpers are appended in layernorm_interface_r46_v1. All other 4737 original complete bodies, every old ABI/header, and 61 other complete unit files remain byte-identical.
The existing no-grad version-3 mean helpers and original sum helpers remain unchanged. The new forward helper records raw kind 8, and uses the existing exactDiv(sum, fromu(count)). The backward path uses exactDiv(normalized_scalar_seed, fromu(count)) once, then preserves the established typed allocation, accumulation, view-scatter, epoch, finish and retirement providers. It uses public MeanBackward0 class 47 and the existing single-parent edge schema.
The graph metadata action adds a bounded versioned response containing the exact high-rank parent sizes and numel. The request, lookup, lease and old response-finishing guards remain in unit27. Its new private payload helper resides in layernorm_interface_r46_v1. The actual unit27 population is 256 declarations and 8181 instructions; unit28 remains 256 declarations and 6116 instructions. No original cap changes.

## Client boundary
Only _tensor.py changes: a version-4 branch in Tensor._reduce; a new _NativeGradNode._rankn_mean_saved_metadata getter; and its dispatch from _mean_saved_metadata. Complete Tensor.sum, Tensor.mean and Tensor.clone method bodies are unchanged. The other 15 client files remain unchanged. A separate clone(memory_format) candidate must be merged by its complete method relation and must not overwrite this file wholesale.
The new tracked route selects only the omitted-dim scalar-output call. The old explicit-dim, low-rank, no-grad and sum paths remain in their original order.

## Complete custody and limits
The whole-Git carrier contains 10 complete originals totaling 9496333 decoded bytes, including the complete 6445389-byte runtime/three-unit relation and 1106150-byte complete113/profile/client inverse, plus actual changed unit files, profile, ENTRY and Tensor source. Every compressed stream was decoded with exact EOF, Adler32, byte length, SHA256 and Git identity checks.
An independent cloud readback applied every whole-unit edit and reverse, compared each actual unit, checked all 4740 original function rows, and restored ENTRY and Tensor source exactly. These are source/text checks, not execution evidence.
New finite reference and native backward application controls are a subsequent identity. This delivery does not grant NaN payload, Inf/overflow, arbitrary metadata mutation, resource-failure rollback, complete GC or native first-trap equivalence.
