# Getter32 graph-ownership query static investigation

These complete source extractions identify the existing opcode96 / subtype7 / action2 path on getter32 SOURCE `9f517e52…` and runtime `9a7ad540…`. They establish no native timing share, optimization benefit, numerical qualification or full3043 pass.

The two capture programs read the whole pinned runtime and both pinned Tensor client files. They retain9 complete HIA functions and all9 graph-related client methods in each client. Both clients' graph methods are byte-identical. The host-bound capture scripts are preserved exactly; source inputs remain unchanged and output files are create-only.

After each successful underlying frame, `_OwnedGraphNativeSession._observed` synchronizes graph owners. `TensorSession._sync_native_graph_owners` holds a strong snapshot of current weak graph nodes and probes each leased node. The probe uses the base transport directly, avoiding recursive observation. Reentrant finalizers can request another pass when the snapshot is cleared.

The action2 handler calls `native_f32_graph_external_owner_r46_v1`. For each queried target, it scans descriptor indices1 through the current state-word8 limit minus1, counts live kind63325 leases targeting that node, validates enabled flags and reference totals, and computes external ownership. Synchronization can therefore repeat the entire descriptor scan once per graph node. Measured native samples or controlled phase measurements are still required to establish its time share.

Any optimization must preserve each frame's ownership boundary, temporary strong-reference lifetime, reentrant releases, closed-transport behavior, invalid-handle and malformed-state errors, and the full numerical/Owner/replay gate. Suppressing probes alone does not preserve that contract.

The root recomputed each selected complete function/method digest and call-name set from the retained source strings and verified that both captures bind the same complete runtime. No HIA or client modification is included here.
