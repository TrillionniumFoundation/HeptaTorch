# Preserved first explicit-retain execution failure

The unchanged 961544 execution packet ran against the exact3424 HIA source and returned FAIL at `cycle1-duplicate-public-gradient:m`. The complete original trace contains 66 public frames, 67 actual entry attempts, 24 complete states and 34 complete tensor captures. It is retained verbatim.

The root's independent data review performs 1,339 checks over every received state, frame, entry, capture, available public physical read, finite reference and retention control. It confirms the original wrong-seed refusal with no gradient binding, the first retained backward, all three leaf gradients and the first m nonleaf gradient. The second and third rounds, final release, and empty Owner were not reached.

The last public getter itself succeeded and returned the same gradient token. Across the complete 699,024-byte Owner, only bytes 186504 (1 to 2) and 186508 (0 to 1) changed. They encode the gradient's public count at descriptor offset 200: raw 1 becomes raw 4294967298. The original `native_softmin_protocol_public_count` decodes these words as counts 1 and 2. All other Owner bytes and the entire gradient geometry, Storage, Version and numerical value projection remain identical.

The newly added runner compared the raw packed word with raw+1. That assertion is incorrect at the first transition to the multi-reference encoding. The separate diagnosis includes the nine complete existing HIA bodies and direct public91 call paths. A new runner and independent-reader revision must decode the original count, keep the duplicate getter, require exactly one additional reference, and release each public reference individually. This publication leaves the original packet and its actual FAIL unchanged.

The earlier outer-driver compact-versus-pretty JSON preflight failure and its strict raw-byte correction are also preserved. The root reproduced one valid and four rejected preflight controls without executing HIA.

This is a complete review of a failed source-model execution prefix. It does not qualify a native image, Torch parity, final cleanup, the planned three-round retained behavior, or a full PyTorch replacement.
