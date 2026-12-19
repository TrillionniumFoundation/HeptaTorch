# Complete main: 63-object source grouping

All 3,722 original main functions now fit in 61 core units plus the two exact original support units. The unchanged original grouping validator accepts every function, ABI identity, per-group function/instruction/block/source/signature limit, module dependency and the original 64-object limit. No function body, original limit or support module changed.

The concrete repair distributes 54 independent heavy leaf functions before their earliest original callers. Those functions contain 7,374 blocks and 11,028 assigned instructions. Their deterministic schedules are complete in `complete-first-fit.json`; other functions preserve their previous relative order. The unchanged original dependency-first-fit then produces 63 objects and 35,223 predicted external calls.

The unchanged original optimizer performs 30 complete moves or swaps, verifies every group again, and inversely restores the complete initial mapping. It reduces the prediction to 35,113. This remains above the strict `<32768` call prediction gate, so it is not a native-admissible final partition yet. Full original budgets and HOLD qualification remain in force.

Six earlier complete critical-order trials are retained with their full group assignments, metric tables, ready selections and results. They require 66 to 69 total objects and failed the object gate. These unsuccessful trials are not global-optimality or impossibility claims.

Reproduction inputs remain the entire normalized 3722 facts blob `62662a9fe9f8eec40c42d5e2091ab4a1e0c27971`, exact original configuration `cd4b9056c88846f689620a2c979d8093c9916a43` and unchanged 32,198-byte planner `70b8bb96a8392336d34b55848dcc6c22911f1873`. Load the complete facts and configuration through `prepare`, call `spreadWholeHeavyLeafFunctions(e,0)`, pass its ordered names to original `firstFit`, then call original `summary` and `optimize`. Every split result index records exact contiguous bytes and whole SHA-256; join all parts without modification.

This is source-level grouping work. It has not emitted the final native source units or run Python admission, the native compiler/linker, native execution or Torch.
