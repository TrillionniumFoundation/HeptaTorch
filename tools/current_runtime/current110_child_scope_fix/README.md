# Complete current110 global-child dispatch correction

The recorded source-stage failure in CI run 52878527761 comes from a Python local binding added in the original3043 validation branch. Its `for child in actual["actual_children"]` binding makes `child` local throughout `main`, including the earlier source-stage launcher call. The complete actual failure report is retained without modification.

The production driver changes exactly two names in that loop: `child` becomes `native_child`. The global `child()` function, all other functions, all original numerical predicates, the 48-process record comparison, and all ten stage resource policies remain unchanged. The full original3043 7/1 inverse and original SGD 8/1 inverse remain immutable. `CHILD_SHADOW_WHOLE_INVERSE.json` is a separate complete two-edit relation.

## Install only these three production files

- `prepared/current110_ci.py` → `tools/current_runtime/current110_ci.py`
- `prepared/CHILD_SHADOW_WHOLE_INVERSE.json` → `tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json`
- `prepared/test_sgd_lifecycle.py` → `tests/current110_entry/test_sgd_lifecycle.py`

The updated test_11 proves the complete chain from the original SGD endpoint through the fixed original3043 endpoint and then through this correction. Its entire old inverse-verification suffix remains byte-identical. All twelve other existing test functions, including the eighteen original extension refusals, are byte-identical. Three new tests cover symbol-table binding, complete-main source dispatch, and nine new complete-relation refusals.

## Actual local validation

The complete updated test file ran under `/usr/bin/python3 -I -S -B`: all 16 tests passed. The isolated main/source fixture runs the complete original and corrected main functions against exact PROFILE/entry bytes and ordinary temporary files. Only external Git/service boundaries and the global launcher are substituted. The original driver reproduces UnboundLocalError before the launcher; the corrected driver reaches the exact global launcher call. The launcher raises a marker before launching a native process. Both fixture stage reports deliberately remain FAIL and do not confer source, native, resource, or numerical qualification.

The first version of the new fixture used a process-wide subprocess mock and interfered with platform inspection. Its original stdout/stderr are retained. The final fixture uses a driver-local subprocess proxy; the production driver did not change during this test correction.

`VERIFY_FIX.py` replays both complete chains, checks the complete source/test inverses, proves all other driver helpers unchanged, evaluates the identical resource policies for all ten stages, and captures both real main/source fixture reports. `COMPLETE_INPUT_MANIFEST.json` lists the exact original dependency bytes used. Existing repository files and the archived CI artifact were only read. No root checkout, Git ref, H process, or native program was changed or executed by this repair.
