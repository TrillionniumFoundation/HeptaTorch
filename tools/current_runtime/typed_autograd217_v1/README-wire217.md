# Typed automatic backward: wire217

This independent 2037-function candidate starts from the exact 2019 aggregate. It adds one finite automatic traversal: an existing op44 differentiable view follows its enabled graph edge to its strict Half/BFloat16 rank5–64 leaf. The caller supplies only the view and seed. The implementation discovers the leaf, computes the contribution through the unchanged wire216 VJP, and owns a persistent leaf gradient binding.

Commands are eight little-endian u64 words:

- `[217,1,1,view,seed,0,0,0]`: backward and accumulate; returns1.
- `[217,1,2,leaf,0,0,0,0]`: acquire the public gradient Tensor, or0 when absent.
- `[217,1,3,leaf,0,0,0,0]`: clear the private gradient binding; returns1.

On this exact2019 parent, ordinary rank-N construction/read/drop is wire147; strict leaf enable is wire202; AD view creation/query/release is wire211. The new command wrapper delegates every old mapping to the complete original command body. It has not yet been combined with the separate transpose2026 layer.

The first contribution becomes a private gradient Tensor through the original gradient reference machinery. Later contributions add into that same Tensor using original typed arithmetic and bump its Version. Existing public gradient handles continue observing that Tensor. Clear removes the private leaf reference; an acquired public gradient survives. Private-to-public republishing uses the original handle rotation and acquisition counters.

There are18 added functions,6 changed complete original functions, and2013 unchanged original bodies. All exact bodies and full forward/inverse transformations are in whole-derivation.json. A real local model failure exposed the old non-F32 gradient audit rejection; the preserved narrow fix admits only the complete strict typed leaf/binding validator. Original failures remain in model-v1 through model-v4.

## Current actual evidence

- Original full parser/partition accepted2037 functions and37 complete units.
- The complete HIA Owner interpreter passed two10-step Half/BF16 cases and7 targeted continuations,39 actual command steps total. Whole Owner images include real late-write/retain model fault injections and byte-identical rollback.
- The unchanged local bounded cold controller built37 fresh objects plus one link. ELF7835648 bytes/SHA256488878cb64fc3085a17f99d26080c13de567ac3e7f0ebf7596dab253aa74f5f4.
- That exact new ELF passed4 actual child runs: Half/BF16 by base-first/view-first release. They captured118 native frames,384 whole Owner observations,106 complete role/descriptor snapshots. Checks include shared-leaf accumulation, private-base backward, clear/recreate, public gradient reference counting/handle rotation, shape refusal, stale-handle refusal, complete multi-command rollback, all8 Storage/Version/owner tables and final reclamation. All children exited0; outer supervision recorded complete stdout/stderr EOF with no forced cleanup.

These finite numerical expectations use independent integer coordinate enumeration and exact typed bits. No new Torch run was performed. They do not establish arbitrary DAG scheduling, nested/nonleaf automatic backward, higher-order derivatives, optimizer updates, or full PyTorch backward compatibility. Historical remote H identities and qualification are not transferred.
