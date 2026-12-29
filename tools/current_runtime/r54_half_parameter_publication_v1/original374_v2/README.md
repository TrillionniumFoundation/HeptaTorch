# Original374: 342 passes and 32 retained failures

Job `1a2c29b22f1-49c7-17f35` executes the unchanged 187 cases through each original client on `bd848a96… / ef0bac92…`. Both complete reports record **171/187**, totaling **342/374**. All 374 native children exit cleanly and 28,864 complete frame pairs are retained. All inputs remain unchanged.

The full 374-case comparison confirms **40 newly passing cases and zero regressions** relative to the preceding 302-pass image. Both complete reports, all 374 status comparisons, all 32 original failures and the first shared-case 69-frame wire record are included. Root independently recomputes the full primary-client comparison and checks both reported populations and all aggregate identities.

All remaining failures involve two Parameters sharing one Half/BFloat16 gradient: four cases per dtype/rank combination (5 or 64) in each client. Both bindings succeed; the subsequent opcode53 audit returns status9. Unbinding restores a passing audit. The full error records remain unchanged for the next implementation repair.

The aggregate exits 1, without timeout, with 3,004 stdout bytes, empty stderr, both EOFs and complete durable output. The wrapper changes only twelve data bindings; original test code, the 31-file closure, 374 cases and native/per-client/outer budgets are unchanged. Full wire-capture archive transport is tracked separately. This partial population does not qualify the complete module or PyTorch rewrite.
