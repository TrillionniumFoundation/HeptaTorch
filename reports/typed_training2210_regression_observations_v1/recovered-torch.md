# Recovered final2210 actual Torch backward regressions

Both additional gates were rerun after the workspace recovery, using the same final2210 executable as `recovered-native.json`.

| Gate | Fresh observed result |
| --- | --- |
| Shared-leaf branching | 12 cases, 84 backward calls, 108 complete transaction rollbacks, and 12 final reclamations |
| IEEE backward | 52 cases and 208 backward calls, including all 65,536 raw16 patterns for both supported backward opcodes and both Half/BFloat16 dtypes |

Both producer processes exited zero. Their original numerical comparisons, raw bit checks, Owner predicates, lifecycle checks and input populations were unchanged. The reference process actually executed the fixed Torch 2.15.0+cpu build at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one intra/inter-op thread. No arithmetic model substituted for Torch.

Before and after each gate, the complete 209,530,490-byte official wheel was hashed and all 12,567 immutable installed members were checked against the fixed official-member anchor. The complete member snapshots and producer inputs were identical. These checks establish the official Torch wheel identity for these runs; they do not claim separate qualification of every private support dependency.

`recovered-torch.json` records complete gate-report and actual-reference hashes, producer identities, execution receipts and the verified archive identities. Each gate was archived independently immediately after completion. Every tar member was fully read back and hashed before the archive was saved to Library. Each archive contains the native executable, complete runtime source, build report, original gate records, actual reference observations, and complete before/after Torch member snapshots.

The shared image SHA256 is `3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73`; its complete 2210-function source SHA256 is `d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58`.

Together with the separately preserved 284/8/6 native runs, these results close this recovery's five assigned backward gates. The original `observed.json` remains an honest historical checkpoint and was not rewritten. This receipt does not qualify the newer 2260-function owned-optimizer candidate or the complete PyTorch contract.
