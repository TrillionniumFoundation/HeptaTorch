# Current page-cursor machine and independent graph

This packet binds the current 110-file endpoint `38d66e18…` (origin index `5a34f7f0…`) to the fresh native image `7679d0be…`. It includes the complete machine controller, its exact 21-edit forward/inverse adaptation, the unchanged independent graph controller, all original controls, complete actual reports, the original MCP receipts and both complete compressed proofs in byte-preserving base64 envelopes.

## Actual results

| Check | Actual job | Result |
| --- | --- | --- |
| All 64 machine objects and original 65 process records | `1a2c08560ce-49c7-12afc` | PASS, 4.972834 seconds |
| Independent complete graph | `1a2c08eaf2d-49c7-12c8c` | PASS, 3.377988 seconds |
| Reusable readonly machine binding, published separately | `1a2c09b954e-49c7-12e64` | PASS, 7.941143 seconds; freshly decoded proof byte-identical |

The complete graph has **8,367 nodes and 28,191 edges**, resolved in **263 dependency rounds**. Maximum stack path is **460,896 bytes**; including the unchanged **4,096-byte reserve**, required stack is **464,992 bytes**. The sum of all frame sizes is **9,067,008 bytes**, which is distinct from the maximum live call path. All 14 original limits, 64 compilation units and 65 compiler/linker processes are retained. The image remains **16,769,024 bytes**, with **8,192 bytes** of headroom under 16 MiB.

The root reviewer fetched and checked all 28 artifact blobs, independently decoded the **3,905,756-byte** complete machine proof and **1,562,297-byte** complete graph, and recomputed every node weight, target set and longest path from the complete decoded machine records. Both original zlib streams and original JSON bytes remain intact. The independent graph run consumes the complete decoded proof; the separately published readonly binding additionally re-reads and re-decodes the original objects.

## Scope

This packet establishes actual machine and graph checks for this exact endpoint. Complete SOURCE admission, numerical qualification and full3043 qualification remain separate, unclaimed gates. The machine packet executes no compiler, linker or native numerical workload. Original cold-launch resource requests are recorded; runtime cgroup/child-getrlimit observations are not asserted by these machine reports.

See [ROOT_REVIEW.json](ROOT_REVIEW.json) for full byte identities, complete root review and artifact inventory, and [REMOTE_DELIVERY.json](REMOTE_DELIVERY.json) for original host paths and immutable Git objects.
