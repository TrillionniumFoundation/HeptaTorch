# SOURCE147 exact input recovery checkpoint 6

This delivery preserves forty additional original fixed-input bodies recovered from complete, already-published Git history. It does not execute or qualify full SOURCE.

## Actual result

The immutable v14 installer specification contains 2,564 logical paths, 1,215 unique byte identities, and 429,365,878 unique bytes. The preceding checkpoint demonstrated 690 identities. This checkpoint's original-byte verifier read all 82 unique Git donor bodies, totaling 7,652,234 bytes, and compared their complete UTF-8 byte sequences against the fixed input SHA-256 and length. Exactly 40 additional identities, totaling 3,738,468 bytes, matched. Every matching original body is preserved without JSON parsing or reserialization.

The cumulative demonstrated byte-recovery count is 730 identities / 242,157,375 bytes. The complete remaining inventory contains 485 identities / 187,208,503 bytes / 637 logical paths. This cumulative count does not assert that all earlier recovered files remain materialized in a single filesystem after executor resets.

The actual passing V8 invocation took 8,817 observed milliseconds. This measures a cloud JavaScript invocation; it is not an invocation of the original Python resource gate.

## Complete bodies and provenance

The complete-donors directory contains all 82 complete Git bodies read by the verifier. COMPLETE40_RECOVERED_TARGETS.json maps the forty exact matches to their original absolute logical input paths and to the complete donor member. ACTUAL_COMPLETE40_RECOVERY.json includes every donor byte count, SHA-256, Git blob identity, and published repository path. The three complete recursive tree API responses preserve source directory membership. Their immutable tree identities are:

- a420c2ac1e4f5130678132a0f28d313ce76a1a62: artifacts/source147/retry-history-v6-v10 (includes v11).
- 05d6e287e58c3906370b0f3b4c7c51c0878f5b44: artifacts/source147/entity-repair-v5.
- 6d24c44e566ab782aaa3a4b8b5ea7a44c067398e: artifacts/source147/retry-history-v2-v4.

These were read from the history reachable when main was bc0078d3e2c23934f55d14c9ee493e288b86c454. Each tree response is complete, not truncated. The delivery verifier checks every donor repository-path membership against the corresponding complete tree. The tree API text is preserved as returned; it is not claimed to be the raw binary Git tree object.

## Verifier correction and actual refusal

The first complete verifier used an incorrect total-byte literal, 7,652,803, for these same 82 bodies. Its actual current V8 invocation refused at the census predicate. ACTUAL_V1_CENSUS_REFUSAL.json preserves this observed failure; it does not infer a result from a previous truncated tool response. The V2 controller changes exactly that literal to the measured 7,652,234. COMPLETE_VERIFIER_V1_V2_INVERSE.json includes both complete sources and the exact one-literal reversible change. All original fixed-input checks and the forty-match checks remain unchanged.

## Reproduction

Use the included strict UTF-8 byte codec, SHA-256 helper and SHA-1 helper. Evaluate VERIFY_COMPLETE_HISTORICAL_GIT_RECOVERY_V2.js as a function, supplying:

1. The complete codec object and both hash functions.
2. inputs/COMPLETE_ORIGINAL_INSTALL_SPEC.json as its exact original text.
3. inputs/KNOWN690_SHA256.json as its exact original text.
4. The 82 complete donor texts with the Git blob identity, byte length, and repository paths in ACTUAL_COMPLETE40_RECOVERY.json, preserving the reported read order.

The function verifies each complete Git blob identity independently, checks original fixed-input SHA-256 and lengths, and returns the complete report. No donor body is executed. Only the verifier and supplied hash/byte functions execute. Git SHA-1 here is used only for normal functional identity verification.

## Scope that remains open

No physical H entity, inode, nanosecond timestamp, process observation, previous copy event, or launch result is recreated by this byte recovery. Fresh physical restoration will require new, explicit entity observations and all original permission and binding gates. The pending H release remains the same unique launch_unknown identity. No H workload, SOURCE process, model, or native runtime was started by this checkpoint.

The original full SOURCE requirements remain: the complete original population and predicates, 180 seconds inner / 420 seconds outer / 2 GiB, same-UID user bus, all six observation points, every permission gate, EOF and reaping. full_SOURCE_admission=false, original32_admission=false, ready_SOURCE_launch=null. The parent agent remains the only main writer.

The original large gate compressed body 51,618,817 bytes / 49895ec7ba5033a547648c71dd115941683e8e73a239ccbd1bf375024cdcf4e0 remains in the missing inventory. Its historical observation content is not fabricated from a new run.
