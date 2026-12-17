# Native F64 rank-N nonleaf partial backward

This independent producer extends the exact complete 3268-function source (10,759,185 bytes, SHA256 727df5263050ec299956620eca9e93886770858b26c3e236bd3c91cbffad65f4). It adds 15 whole native HIA functions and replaces only partial_command, retaining its entire previous body as fallback. All other 3267 existing function bodies stay byte-identical.

The selected family is the frozen 3268 F64 rank 5..64 nonleaf family: sigmoid/tanh prefixes and suffixes, and bounded two-matmul graphs. Admission uses the complete original graph predicate. Low-rank and F32 requests use the entire original dispatcher. Active nonleaf retain_grad is explicitly rejected before VJP; retain_graph 0 and 1 are supported by the new path. Existing fill guards and ordinary backward57 are unchanged.

The native engine allocates private pending-edge, heap, gradient and mark tables. Reachability marking counts every required edge, including duplicate edges, and never examines unrelated dead descriptor rows. Execution reuses the complete original partial_push/partial_pop/history_key_less/history_order implementations. A ready leaf therefore has the original priority; shared parents are queued only after all contributions have merged. Descriptor order is used only for the marking pass.

Each popped node checks its own Saved state, computes its native VJP, releases Saved only when requested, and advances the protocol counters after completion. Runtime 6 and 10 preserve already completed nodes and return the original record.value and 32-byte payload protocol. Other errors retain the original transactional rollback. Private unconsumed contributions and scratch holds are released through the original ownership primitives. The external seed is copied through a complete, reversibly specialized native seed function and is never adopted as a leaf gradient.

Source gates verify complete input inventory, every full changed/new SSA body, call arities and a nonrecursive call graph, complete specialization inverses, exact reconstruction of the entire 3268 parent and all untouched bytes. The two cold builds retain the complete original builder, compiler/linker identities and product comparison. Source admission alone grants no native or numerical qualification. Actual evidence is published separately, with every incomplete scope retained.

No Torch code or native output is used to predict native mathematics. The original fixed reference is used only after an independent actual native observation. Full PyTorch parity is not claimed.
