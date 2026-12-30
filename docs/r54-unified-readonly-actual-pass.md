# Unified full read-only machine replay: actual PASS

The unified source/native endpoint has now completed a separate actual read-only replay of the entire original 64-unit machine verifier. The original 65-process records, complete source ABI, object machine frames, call matrices, and stack paths are re-read and recomputed. Its whole 4,112,297-byte proof exactly matches the complete recorded machine proof.

## Actual execution

| Stage | Job | Result |
| --- | --- | --- |
| Install 35 controls | 1a2c80f3611-49c7-257f3 | PASS; 9 complete Python files compile and all 14 inverse documents check before writes |
| Read-only replay | 1a2c80f9743-49c7-25808 | PASS; exit 0, no timeout, complete stdout 765 bytes and stderr 0 bytes |

The replay completed in 5.618379359 seconds under the original 600-second CPU/outer limit and 4 GiB memory limit. Its outer controller re-read 888 distinct inputs; the inner reusable machine verifier re-read 868. All observed inputs were unchanged. All 64 units and all 65 original build records were checked. Maximum stack path remains 464,224 bytes; total required stack including reserve remains 468,320 bytes.

The new run is bound to unified source index `378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761` and the freshly generated 16,773,120-byte native image `da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d`. The image cap remains 16 MiB with 4,096 bytes of headroom. Every original limit is preserved.

## Reviewable records

- [Complete actual report](../tools/current_runtime/r54_unified_readonly_v1/actual/REPORT.json).
- [Actual handoff](../tools/current_runtime/r54_unified_readonly_v1/actual/HANDOFF.json).
- [Complete compressed fact and original binary-read responses](../tools/current_runtime/r54_unified_readonly_v1/actual/COMPLETE_READONLY_FACT.envelope.json): 69,385 compressed bytes, 641,418 decoded bytes. Root independently checked full SHA256, the exact single zlib extent, EOF, decoded JSON, and input population.
- [Root actual review](../tools/current_runtime/r54_unified_readonly_v1/actual/ROOT_REVIEW.json), [prepared source inverses](../tools/current_runtime/r54_unified_readonly_v1/ROOT_INVERSE_REVIEW.json), and original H process records accompany the executable controls.

The complete original machine-definition prefix and original computation spans are preserved. The actual binding changes only the recorded machine job and complete watched-input population in the factory, then reconstructs all six generated binding artifacts and compares every installed byte before replay.

## Acceptance scope

This result closes the unified input's complete read-only machine replay. It executes no compiler, linker, native application, or Torch oracle during replay. Full SOURCE/model acceptance, original32, full3043, and newly changed HIA source generations still need their own runs. Numerical or full PyTorch qualification is not inherited from equal image bytes or this read-only result.
