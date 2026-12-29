# Same-unit forwarding capacity candidate on bf27

This package replaces nine exact duplicate HIA function bodies with same-unit calls to their unchanged canonical bodies. It is intended to recover native-image capacity before adding the 38-function high-complex extension. The current parent native image is 16,769,024 bytes, only 8,192 bytes below the unchanged 16 MiB limit.

## Exact input

The source INDEX is 39,023 bytes with SHA-256 bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452. Its aggregate runtime is 15,685,131 bytes with SHA-256 7214fc172750d5ad1521dbef62b682de9e75f82e522dd097e5a2860764b2fd93. CURRENT18_WITH_GRAPH.json contains all nine aliases, all nine canonical bodies and the complete 4,461-function aggregate call graph. The input extraction read all 110 indexed source/client files and checked every physical owner against the aggregate. The extraction script, durable launch, streams and terminal state are included.

## Change and checks

SPEC.json records all complete before/after functions, ABI and effect declarations, exact inverse information and 36 negative controls. BUILD_FORWARD9.js constructs the proposal from the complete input packet. Each wrapper makes exactly one call with the original entry arguments in their original order, then returns that result. Expanding that call restores the previous body byte for byte after the function-name substitution. Imports, exports, clients, physical units and aggregate function count remain unchanged.

The nine functions remove 355 assignment instructions and 52 basic blocks. Combining them with the disjoint 38-function high-complex proposal yields 47 changed functions, a net reduction of 61 assignments and 20 blocks. Every canonical body remains unchanged by that composition. The complete reachable call graph of each selected canonical body was checked again after composition: no alias cycle or missing target was found.

These are source and static-control results. Assignment counts do not establish image-byte savings. The extra call frames require the original machine and stack checks. The 64-unit structure gate, 65 fresh compiler/link children, original 14 limits, 16 MiB native limit, original numerical populations and SOURCE admission still apply to the combined candidate. No model, cold, native, Owner, full-196 or SOURCE qualification is inherited from the parent or from a different native image.
