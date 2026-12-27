# Query SSA capacity repair and preserved cold rejection

The original 5c2bd197 source gate passed, but its fresh original cold build failed: 28 compiler objects completed, scan3920v1_27 exited 2 with empty streams, 35 units and the linker were not started. No new native image or original318 result exists for that source.

Root independently read all 14 archive blobs, verified all 78 embedded original records and reread all 173 indexed original files (48,681,490 bytes) in place. The failed complete query contains 2,056 declared SSA names, highest slot 2,055. The fixed compiler permits highest slot 2,047. The original build, controls, actual process/stream records and failed compiler input remain available without rewriting their outcomes.

The accompanying HIA query projection removes five block parameters and three redundant results across four blocks. Its complete query has 2,048 names, highest slot 2,047. Root checked both complete transform directions and all 195 unchanged calls. The published actual read-only symbolic verifier proves identical predicates and edge values, retains 98 other blocks, and rejects kind/rank/birth mutations. The initial verifier failure and complete verifier inverse remain preserved.

This commit records a source repair and actual failure evidence. The repaired combined source, fresh cold build and original native regressions are separate subsequent gates. The effective complete integration parent is 0d7b2fdb; failed 5c2bd197 is only the local delta predecessor.
