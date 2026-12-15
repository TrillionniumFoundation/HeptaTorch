# Complete221 references and first attempts

The archive contains all 148 current strict-reference records, all 136 original220 reference records, their full staged producers and custody processes, and the completed first source/model/build failures. It has 435 tar members and 390 regular files. Every archived member was compared byte for byte with its selected original, and the complete gzip stream was compared byte for byte with the original tar before publication.

- Archive size: 16,289,373 bytes.
- Archive SHA-256: `a6ee143b6b5f9a27eb7930970b9b52e7b66aad3d80b25dd61118d1a4ac4fdfdc`.
- Git blob: `020bc2a5b35080b8cf3c27e10742868ae1c1395c`.
- Actual prepared and remotely confirmed commit: `64dc10cceba426ca6a6e68ad8ac7d69f6dedaf8e`.
- Exact original parent: `530f9279681ae9ef5af616e4b6fe8e861f213b3e`.

The first publisher exited with failure. A separate recovery preserved that failure and retried only the exact prepared commit under the original empty-ref lease, with complete Git streams captured. The GitHub API now independently confirms the remote branch equals the prepared commit and all eight original blobs match. At this checkpoint the H transport has not returned the recovery process's final authority; that remaining authority will be recorded separately. The original failed attempt is not relabelled as successful.

This archive does **not** qualify the current 148 native cases or the inherited 136 native cases. Those complete original gates and physical replays use separate, retained process identities. Their actual terminal results are required independently.
