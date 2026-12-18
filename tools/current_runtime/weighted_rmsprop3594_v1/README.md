# One source for weighted losses and F64 RMSprop

This complete 3,594-function HIA source combines the class-index weighted CPU F32 NLL/cross-entropy implementation with CPU RMSprop F32/F64 parameter and scalar-step state paths. Both forks share the exact joint3471 parent. The compositor uses all complete parent source bytes, discovers their complete function bodies, checks the exact disjoint replacement sets, and combines every addition.

The weighted fork replaces three class-index loss entry points and adds twelve functions. The RMSprop fork replaces four shared-parent entry points and adds 111 functions over joint3471. Their changed sets and new namespaces are disjoint. All 3,464 other shared-parent functions remain byte-identical. Removing the opposite fork's complete additions and restoring the exact entry bodies recovers each complete parent file, including its original header and ordering. A third inverse recovers the complete shared parent.

Every candidate function passes the original SSA/type/CFG checker and the original 2,047-slot limit. The unchanged dense parser consumes every byte; the original call checker verifies all call arities, the complete acyclic call graph, and the unchanged external dependency set. Four source construction controls cover a duplicated weight helper, a missing helper, and separately reverted optimizer/loss dispatch bodies. These source checks are separate from numerical acceptance.

## Reproduce the source

Supply the three complete frozen source files to this producer. They are checked against full byte and SHA256 identities before any composition. The source lock checks all six consumed implementation files.

```sh
python3 -I -S -B tools/current_runtime/weighted_rmsprop3594_v1/compose.py \
  --joint3471 /path/to/joint3471/aggregate.hepta \
  --weighted3483 /path/to/weighted3483/aggregate.hepta \
  --rmsprop3582 /path/to/rmsprop3582/aggregate.hepta \
  --output /tmp/heptatorch-weighted-rmsprop3594-source
```

The shared parent is reproducible from the complete optimizer132 archive under `reports/joint_training3471_v1/complete-optimizer132-v1`. The weighted producer is `tools/current_runtime/class_index_weighted3471_v1/compose.py`; the F64 RMSprop producer is `tools/current_runtime/owned_rmsprop_f643582_v1/compose.py`, with its original parent chain.

The exact composed source is **11,612,293 bytes**, SHA256 **6cc916fe3375d1b7d43e7c87e7088b847d7c9868319283d096b804df9deb9d11**. Actual independent Primary and H executions produced the same complete source. H job `1a2899cc9ef-774e-59f2` ended with authoritative exit 0 and 626/0 full stdout/stderr. The complete process and source proofs are retained under `evidence`.

## Acceptance scope

This entry publishes an actual source composition. Parent producers were not rerun by the compositor, and neither parent's native or numerical qualification transfers to the new image. The new image must pass its own complete paired build, original resource gates, the complete RMSprop public matrix, weighted loss matrix, and affected original regression/end-to-end gates. The complete PyTorch acceptance ledger remains open.
