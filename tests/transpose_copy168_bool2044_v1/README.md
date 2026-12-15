# Finite transpose gate for the Bool-copy successor

The eleven runtime files retain the original 72 recipes, both release orders,
144 lifetimes, all 16 protocol controls, the eight-table Owner auditor, transport,
physical observer and release/rollback predicates. original-validation-plan.json
is the unchanged historical document.

gate.py derives canonical Bool output bytes in its integer coordinate model.
The legacy-plan guard applies the same explicit semantic change to its old
intended output. Source recipes, raw inputs, actual observations and reference
observations remain separate. Every strict comparison function is unchanged.

qualify.py and compare-reference.py initially have an unbound ELF identity.
After the actual new cold build, run freeze_entry.py with --binary-sha256,
--binary-bytes and --output (a fresh directory). It verifies all eleven inputs
and changes only qualify.BINARY_SHA, qualify.BINARY_BYTES and comparer.BINARY_SHA.

Run the derived qualify.py with --build NEW_NATIVE_BUILD, --binary
NEW_NATIVE_BUILD/heptatorch and --output NEW_NATIVE_RECORDS. The derived
compare-reference.py accepts --native NEW_NATIVE_RECORDS, --reference
ORIGINAL_REFERENCE, --reference-report-sha256, --reference-observations-sha256
and --output NEW_COMPARISON_JSON.

The qualifier rechecks the source, tools, 37 objects, link process, complete
streams and new ELF before any native child, then repeats the build binding.
This package is unexecuted. Original failures and prior candidate results
remain historical evidence; they provide no successor native qualification.
