# Low-rank F32 double-matmul baseline24

This independent population contains ranks 2, 3 and 4, the unchanged left/right/shared/two graph topologies, and both public backward57 and backward58: 24 cases, 54 forward matmuls, and 72 leaf inputs. The only literal-case edits are the name rank prefix, rank, input shapes, and seed shape. No expected tensor values are generated.

`prepare.py` reads all 38 original native source files and all 30 original reference source files from their existing physical roots, verifies every fixed byte, and creates separate preserved basis and derived capsules. The original complete source checker executes against both untouched basis capsules. The new checker additionally verifies the complete 4/11/11 metadata inverses, literal population, eight actual rejected corruptions, all source bytes before/after, and unchanged complete `observe`, Torch driver, tensor observer, and runtime-profile code. The generated capsule `source-proof.py` delegates this complete checker; no old predicate is disabled.

The native baseline will use the actual 692ed27a image and full paired admission before and after execution. The new fixed-reference run will execute the original eleven predicates and all 24 observations in one actual private Python process, under its original lock and complete before/after physical custody. Old16 reference values and qualification are not transferred to the new population.

This source preparation has not yet executed native code or Torch. Source-only checks do not establish numerical qualification. Original source audit, native16 and strict16 receipts remain independent evidence.
