# Typed permute and F64 mean AD: combined HIA source

This candidate composes the typed no-AD permute and root-release changes with the complete current F64 mean AD source. It is a separate candidate and does not modify the direct 4012 native pipeline.

## Exact source composition

The cumulative component contains 13 changed original functions, 7 unchanged added helpers, and 8 changed baseline units. Relative to the complete mean AD parent, only units 49, 54, and 55 change; the other 61 units are identical. Relative to the typed parent, the complete mean changes remain present in 7 units.

- Unit 49 adds the exact typed halfgraph2914 release guard to the mean AD parent. Its mean validator, backward, and release changes remain byte-for-byte intact.
- Unit 54 merges the two sd_permute_tensor successors from their identical 13,483-byte original. The typed interval begins at byte 896. The mean intervals begin at original byte offsets 7583, 7988, and 8269. The complete constructor verifies the intervals are disjoint, that both application orders produce one identical successor, and that both inverses recover their exact parent functions.
- Unit 55 retains the exact typed to_command permute admission change. Its full source matches the typed parent.

The 13 changed original functions and all seven helpers have complete sources in complete-component.json. complete-function-forward-inverse.json includes both full parent-route deltas and the complete overlapping original, typed, mean, and combined functions. complete-64-unit-inputs.json identifies every baseline, typed-parent, mean-parent, and candidate unit.

## Derived static results

| Quantity | Combined source |
| --- | ---: |
| Core functions | 4,012 |
| Native source definitions, including support | 4,040 |
| Global exports | 4,023 |
| Function signatures, including imports | 9,763 |
| External declarations | 5,723 |
| Actual call sites | 45,408 |
| External call sites | 31,837 |
| Units | 64 |
| Aggregate bytes | 13,364,372 |

The unchanged qualification owner probe produces 4,041 scoped definitions, 45,416 call sites, and 31,844 external call sites. Both external-call totals satisfy the original strict limit of fewer than 32,768.

The source constructor completed 1,028,650 checks. It reparses every complete unit and recalculates every function signature, actual call argument/result ABI, earlier-provider import ABI, local acyclic traversal, scoped global traversal, and call count. Changed units must reproduce the original canonical DFS order, sorted imports, and original-plus-added exports. It reconstructs every whole unit and the entire aggregate forwards and backwards to the baseline and to both exact parent sources. Counts are derived from source, rather than used as substitute assertions.

The candidate aggregate SHA-256 is 412441fae984de865fa50ff3dfa1c28e440b6211ffc46730d5ab88a540fdcda8. Its logical Git-blob identity is fb04edb4b5f06e2dd263458b5378da51ca63c7c1. The aggregate is reconstructed from the pinned 64 units and the pinned original aggregate order; no oversized logical aggregate blob is created or fetched.

Complete signatures, typed import bindings, per-function body identities and callee multiplicities, local DFS orders, and both scoped global DFS orders are stored in source-graph.json.parts-manifest.json and its 20 physical parts. Each graph part is at most 600,000 bytes. The logical graph body must be reconstructed in ordinal order and checked against its whole identity.

## Replay

complete-replay-inputs.json lists every physical input, the exact program and input identities, the entrypoint, and the identity-helper bootstrap. Read each listed body completely and verify its byte count, SHA-256, and Git-blob identity. Pass the parsed construction input as I, the verified bodies indexed by blob SHA as B, and the identity helpers as H to buildTypedPermuteMeanADUnion(I, B, H). The returned files contain the complete generated source and evidence. The program does not change refs or run native tools.

To materialize the candidate, use each candidate pin in complete-64-unit-inputs.json as the corresponding manifest units/<name>.hepta file. Only the three newly composed unit paths are duplicated in this candidate prefix; the remaining unit bodies are retained at their existing immutable identities.

## Qualification boundary

This is hosted JavaScript source construction and validation. No CPython execution, HIA compiler execution, native runtime execution, or PyTorch execution is claimed by this candidate. Both parent source proofs are bound by exact identity; their native qualification is not transferred to the union. Full rewrite acceptance remains 0/2,590 operations, 0/688 derivatives, and 0/17 subsystems.
