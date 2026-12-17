# Rank-N leaf matmul: opcode 58

This component adds the public partial-backward protocol to the exact 3204-function direct-leaf F32/F64 matmul runtime. It selects only matmul nodes with at least one rank 5–64 parent and preserves the entire old partial_command body as the fallback.

The new source contains 3207 functions. Only partial_command changes among the 3204 parent functions. The three additions are ranknmmad3128_previous_partial_command, ranknmmad3128_partial_backward and ranknmmad3128_partial_execute.

For a successful direct-leaf graph, the 32-byte progress payload contains [0, 1 + distinct_required_leaves, distinct_required_leaves, 0]. Shared input leaves count once. A saved-Version mismatch uses runtime error 6; reuse of a released graph uses runtime error 10. Both preserve the original opcode 58 distinction between a transport refusal and a committed semantic runtime error. Shape, dtype, retain, public identity and output-capacity checks remain explicit. The normal opcode 57 path and its whole backward function are unchanged.

The composer checks every new or modified function with the original SSA, call-arity and call-DAG gates, restores the entire parent source through a complete inverse, and proves that the other 3203 whole functions remain identical. All source values and derivatives execute in HIA.

Run the exact six-file package with Python -I -S -B:

    python3 -I -S -B tools/current_runtime/rankn_partial3207_v1/compose.py \
      --parent /absolute/path/to/exact3204/aggregate.hepta \
      --output /absolute/path/to/fresh-output

The parent must be 10443083 bytes with SHA-256 95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188. The admitted output is 10458245 bytes with SHA-256 53ed0c26de0e474b261db27f979c82ec6cecf6dedb8a8963aa5889c9aedc14b0.

## Qualification state

The complete source admission report is durable in this directory. Before the cloud executor reset, actual native controls and 106 finite numerical observations passed, including 10,656 fields compared with the fixed Torch reference. Their raw native files were in the reset temporary filesystem and were not uploaded successfully. They are recorded as history and confer no durable numerical qualification on this component. The partial boundary suite began; its terminal report was not read before the reset.

The next gate is a fresh desktop execution with complete raw records retained, including saved-Version error 6 and actual allocation-failure rollback. No full PyTorch rewrite completion is claimed.

The separate 3204 recovery archive described in reports/rankn_leaf_matmul_ad3204_v4/recovery-r125-archive.json was successfully saved before the reset and retains its fresh 106-case raw evidence. That qualification does not transfer to this 3207 image.
