# Exact four-active-axis typed leaf layouts

This successor extends the frozen actual2895 HIA source. It preserves all three previous public geometry, plan and decoder bodies as complete aliases, adds six HIA helpers, and changes only their three dispatch bodies. All other 2,892 parent functions remain byte-for-byte identical. The complete 2,895-function parent is reconstructed and compared during composition and every full build binding.

## Production behavior

For Half and BFloat16 leaves with exactly four nonsingleton positive-stride axes, positive element count at most 262,144 and rank at most 64, the new creation predicate decides injectivity exactly. It checks the entire allocated Storage span and guarded shape product before doing bounded integer arithmetic.

The two smallest extents k and l satisfy k*l <= 512. The remaining pair is oriented using the exact gcd criterion and one modular inverse. The collision checker enumerates all necessary signed differences of the two smallest axes, including the zero combined offset, and solves the bounded pair equation with explicit unsigned subtraction guards. The decoder then searches at most 512 planes and reconstructs the logical destination using the original output stride weights.

A private 160-byte plan uses marker 67. Original markers 0 through 66 route through their complete preserved bodies. The plan holds are allocated and released through the unchanged original transaction and saved-Hold path. Predicates and decoding do not allocate or write Owner state. Arbitrary corrupted private plan validation and independence from the original host rollback contract are not claimed.

Negative strides, zero-size and zero-stride layouts keep their original dispatch behavior. Overlapping input leaves and nonseparable layouts with more than four active axes remain outside this added domain. No numerical gradient kernel, dtype conversion, accumulation order, Version operation, retained-copy operation or cleanup rule was changed.

## Actual evidence

The complete source has 2,904 functions and 9,536,677 bytes, SHA256 07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6. Its complete parent inverse, 206 new internal call arities, all function SSA/block checks and acyclic native call graph passed. The exact frozen generator independently regenerates all 65,738 kernel bytes.

One independent cold build completed all 55 objects, 56 native compiler/linker processes, 17 complete outer inputs and three complete outer process captures. Its ELF is 10,952,704 bytes, SHA256 ef8d53ccdbaeb18a9b05e6c181118db970ed6d69d15e6ab17e0c7f763c6e86c9. The original full artifact reader and exact entire-parent recomposition passed.

The frozen four-case counterexample population was then executed on this new ELF: both dtypes, identity and direct-view routes, 12 backward calls, 168 frames, 636 complete Owner observations and 151 unique Owner capsules passed. A fresh pinned three-loaded-member Torch reference produced the same complete 51,782-byte reference as the earlier counterexample. The full original numerical, physical Storage, Version, held-copy, canary, release and cleanup predicates and 900-second timeout were retained; complete build binding matched before and after.

This evidence qualifies that four-case population. Original32, original24, original816, arbitrary four-axis shapes and the maximum-cost 512-plane domain are separate actual gates; prior-image results are not transferred. The complete PyTorch rewrite remains unfinished.

The first source-admission attempt misspelled the name of an unchanged protected alias. Its failure is retained; only that proof-list name was corrected, and no HIA bytes changed. Native compilation and the four-case run had clean terminal results.
