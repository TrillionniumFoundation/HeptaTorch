# Original-Tensor Saved220: complete HIA source and ROOT verification

The frozen 2090 aggregate is extended to 2115 HIA functions: 25 additions, seven complete replacements, and 2,083 byte-identical old functions. The original 219 snapshot contract and 217/218 numerical/autograd bodies are unchanged. [Production source](../../tools/current_runtime/typed_saved_original220_v1/README.md), [whole review](whole-review.json), [source master](master.json) and [ROOT actual composition](root-source-review.json) preserve the complete implementation.

Wire220 admits only CPU, no-AD, no-history, non-view roots in six dtypes, rank 0 through 64 and the inherited bounded geometry/storage domain. Saved retains the original Tensor descriptor and UID through one private reference and one node reference. Storage and Version are borrowed through the retained Tensor row. Unpack acquires an existing public reference or republishes the original descriptor after the last public handle has disappeared.

The exact Saved-slot census is checked against descriptor312; descriptor208 includes that private count plus existing view-root retention. The optimizer audit counts Saved references before its original equality and cleanup. New borrowed rows skip direct Storage/Version reference increments only after complete structural validation. Old geometry validators are retained as whole delegated bodies; the narrow fallback requires a positively retained, fully validated new no-AD root.

Version equality is checked on check/unpack. Stale Saved records remain releasable. Generic release does not enter graph collection, preventing the prospective recursive release/collection cycle; collection remains at the public wire220 release boundary. The earlier uncompiled text draft is preserved separately as evidence.

ROOT matched every source file and the complete parent aggregate to the current Git tree, checked all seven whole replacements and 25 additions, and reconstructed the complete old source through the inverse. ROOT then executed the unchanged original composer: exit 0, empty stderr, and all three complete outputs were byte-identical (aggregate 6,683,011 bytes, inverse 583,238 bytes, source report 19,149 bytes). Original typed SSA checks cover 32 changed/new bodies, 486 blocks, 2,599 instructions and a maximum of 13 block parameters under the unchanged 16-parameter cap.

[Own cold construction](../typed-saved-original220-cold-local-v1/README.md) independently built 39 objects and a link and admitted all 123 artifacts. Native lifetime measurements and official raw identity remain separate stages. This source closure does not grant complete SavedVariable, hooks, forward AD, nonleaf-output reconstruction, differentiable-view or full-autograd compatibility.

Default remains 800 functions / 15 units. Full contracts remain 0 / 2,590, 0 / 688 and 0 / 17.
