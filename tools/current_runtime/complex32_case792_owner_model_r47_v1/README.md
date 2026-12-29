# Complex32 original case 792: HIA Owner and three-backward model

V6 passed the complete frozen case 792: complex32 to float32, dense rank-one shape [6], explicit copy, tracked input, and the original three backward seeds/retain flags. All three gradient byte strings, metadata and versions match the fixed reference. The model executes complete HIA allocation, descriptor publication, cast, backward, Owner audits and release paths, with 363 visited functions, 18 negative Owner controls and eight positive Owner controls.

Execution took 5.247275285015348 seconds under the unchanged 180 CPU-second, 180 wall-second and 2-GiB limits. It is a component model, with explicitly pinned word-reader projections. It does not qualify the Python client, SOURCE, compilation or native image.

The first five failed runs and their original outputs remain intact. V4 exposed a real product audit rejection for tracked complex32 leaves; V5 repaired that complete HIA audit function. V6 changes only the fixture lifetime: it uses the original literal reader's fixed shape scratch and compares final state against an independently executed original descriptor-page allocation. All eight Owner tables must match that baseline exactly, no live tensor descriptor may remain, and five fixed census mutations must reject. The cached descriptor page is accounted for explicitly.

All six original compressed proof streams are complete. The publication retains 217 original logical files and complete before/after source relations. ROOT_REVIEW.json records the independent whole-byte checks and 24 reversible source/control relations. A default offline archive reader and its actual execution will be published separately.

Physical 64-unit composition, preservation of the later `to_tensor` ingress fix, both client routes, complete SOURCE and native acceptance remain subsequent work. Full PyTorch qualification remains 0/2590 native declarations, 0/688 derivatives and 0/17 subsystems.
