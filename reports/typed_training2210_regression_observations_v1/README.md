# Final2210 regression observations before executor disconnection

This receipt records four completed local regression reports that were directly read and hashed on the exact empty2210 application. It is a bounded observation, not a reconstructed replacement for the original report and raw files.

The application source has2210 HIA functions and SHA-256 `d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58`. Its8,396,800-byte native ELF SHA-256 is `3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73`.

| Gate | Directly observed result |
| --- | --- |
| Shared-leaf branching12 | Fresh actual Torch/native comparison passed;84 backward calls,108 transaction rollbacks,12 complete reclamations |
| IEEE backward52 | Fresh actual Torch/native comparison passed;208 backward calls |
| Family isolation8 | Native suite passed;16 committed backward calls,200 complete-Owner refusals,536 frames |
| Layout/autograd interleaving6 | Native suite passed;42 backward calls,42 layout successes,492 frames |
| Frozen original finite284 | Last direct read was RUNNING with267 completed cases; no complete284 result or final exit code was observed |

All four completed reports identify the same new ELF. The final file sizes and complete SHA-256 values are retained in `observed.json`. Original inputs and assertions were not changed. The isolation and interleaving runs are native regressions, not fresh Torch oracle collections.

Before and after the branching/IEEE actual-reference processes, the complete official209,530,490-byte Torch wheel and all12,567 immutable installed members were checked. Both complete snapshot files were2,232,901 bytes with the same SHA-256 `3c513243748fdcdae424fe05ddd032f39870c73c4a2cf081c47364ca5e196a50`; every captured member and source input was equal. The reference was Torch2.15.0+cpu at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 dispatch.

The execution host disconnected before the new raw-regression archive was completed. The raw files had been written locally and were temporarily inaccessible at publication. This receipt does not claim they were exported to durable storage. It does not infer a complete284 pass, transfer the older2191 qualification, or claim a full PyTorch rewrite. A later recovered or newly executed complete gate needs its own exact evidence record.
