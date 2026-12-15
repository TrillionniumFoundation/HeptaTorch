# Recovered final2210 native regression records

The three native gates below were executed again after the temporary workspace reset. Every run used the complete final2210 executable with SHA256 `3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73` and source SHA256 `d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58`.

| Gate | Complete observed result |
| --- | --- |
| Original finite successor corpus | 284 cases, 1,174 backward calls, 2,026 transaction rollbacks, 12,362 frames, 17,428 complete seventeen-field images, and all 284 cases reclaiming all eight tables |
| Session family isolation | 8 cases, 16 committed backward calls, 200 exact Owner refusals, 16 complete reclamations, 48 neutral empty-gradient checks, 24 allocation-plus-empty-query checks, 8 successful compound family selections, and 536 frames |
| Layout/autograd interleaving | 6 cases, 42 backward calls, 42 successful layout operations, 42 complete layout rollbacks, and 492 frames |

All three producer processes exited with status zero. The original producers, frozen mathematical expectations, complete Owner comparisons, and reclamation predicates were unchanged.

`recovered-native.json` records the complete report identities, producer hashes, exit facts and archive identities. Each gate's entire record tree, stdout/stderr, execution receipt, exact executable, runtime source and build report were archived immediately after its completion. Every archived member was fully reread and SHA256 checked, and each archive was saved to Library independently. A preceding 201-case RUNNING checkpoint was also saved; it was never labeled a full-population result.

These runs do not execute Torch. The original finite corpus uses its unchanged frozen expectations with the already explicit nonfinite successor mappings. Fresh shared-leaf and IEEE Torch comparisons after this workspace recovery remain pending in this receipt.

The earlier `observed.json` is retained as a historical observation. Its last directly readable finite result was 267 cases with RUNNING status. That temporary report did not survive the workspace reset; this complete284 claim comes from the new execution and its preserved original records. It does not retroactively upgrade the earlier partial result.

Archive readback proves the complete retained file bytes. It does not claim an additional independent semantic replay of every Owner snapshot. This bounded regression result does not qualify owned optimizer state, momentum, or the whole PyTorch contract.
