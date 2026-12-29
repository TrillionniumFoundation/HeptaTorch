# Tracked complex64/complex128 integer copies: native read candidate

The earlier complete native diagnostic recorded status 9 for twelve tracked complex64/complex128 conversions to bool, uint8, int8, int16, int32 and int64: cases 2466, 2469, 2472, 2475, 2478, 2481, 2484, 2487, 2490, 2493, 2496 and 2499. The six complex32 integer conversions already pass.

Two complete existing HIA functions change. The public route extends its exact integer/bool predicate to the already declared complex source set (7, 8 and 13), retaining tracked-only, inline rank, memory-format and complete graph checks. In half_copy_tensor, only a tracked complex64/complex128 source and one of the six nondifferentiable targets selects the new read branch. It validates the complete existing complex AD graph, obtains the element address through the existing checked rankN helper, and reuses the original two-component load and conversion code. Integer outputs retain zero requires-grad; bool retains the OR of both component truth values.

The original complex_element_address_v1 no-grad condition is unchanged. Other branches continue to call it. Global complex arithmetic operators receive no broader admission. The copy owner already imports complex_ad_graph_state_r46_v1 and owns the checked address helper: no function, signature, export or import is added.

Both full functions and exact inverses are frozen here. This is not a new native or SOURCE result. Integration must bind the latest complete parent including the complex32 rankN and integer fixes, run all 64 original units/14 limits/SSA/CFG checks, rebuild all 65 compiler/linker children within 16 MiB, then compare these twelve original cases and previous controls through both complete clients and the original Owner/replay observer.
