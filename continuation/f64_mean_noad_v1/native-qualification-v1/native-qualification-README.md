# F64 mean: complete candidate execution pipeline

This pipeline compiles the current 64-unit HIA candidate, stages two separate native builds, and compares both real executions with the fixed PyTorch reference. The candidate adds the no-autograd float64 mean implementation to the current 4011-function source. It preserves the original Runtime, Owner observer, journal and supervised process boundary.

The HIA mean kernel traverses the logical tensor in order, accumulates in float64 and divides by its element count. Its admitted new domain is float64, no gradient, rank at most four and at most 256 elements. It allocates an independent scalar result and preserves the original storage, version and release rules. Other existing dtype dispatch continues through the original reduction implementation. PyTorch reduction order can differ; the 72 planned paired comparisons use the fixed strict comparator and preserve numerical differences.

## Actual execution

The workflow is `.github/workflows/hia-f64-mean-noad-native-qualification.yml`. Its existing SOURCE environment name remains exactly the name required by the original source-workspace contract. The complete driver, fixture and dependency identities are checked before execution. The fixture contains 138 files; checkout verifies those files and the fixture itself.

The workflow prepares the complete current source, performs two independent 64-unit native builds, and runs the original build gate. It then starts one PyTorch reference process and two native Runtime processes. Each native suite runs 36 paired cases, 12 native-only rejection/lifetime controls and one final original empty-Owner proof. The collector saves both complete comparison reports before deciding the outcome. Both process outputs and failure records are retained even when a child or comparison fails.

The build commands write under `$F64_MEAN_SCOPE/native`; the driver receives that parent and loads `native/build/result.json`. Both original artifact-transport steps use this same scope. The workflow retains the complete output scope and original archive payloads.

## Verification already performed

The complete source/component construction, support programs, build gate, driver, fixture and workflow have been replayed as source transformations with full original-source recovery. Independent reviews cover the Runtime loading interface, fixed reference boundary, suite/API interface and final native stage/load interface. The new workflow preserves 41 original steps byte for byte, changes eight steps and omits three old-suite steps only from this new workflow.

These source results do not establish successful compilation or numerical equivalence. Actual compilation, native execution and PyTorch comparison are pending this workflow's CI result. The reports retain every original result and distinguish local native observations from cross-backend comparison. This is a finite mean extension; the full PyTorch rewrite remains open.
