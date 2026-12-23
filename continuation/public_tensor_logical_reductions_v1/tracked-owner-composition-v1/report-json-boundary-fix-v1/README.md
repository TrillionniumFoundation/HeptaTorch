# Logical/tracked SOURCE report boundary repair

This candidate repairs the report-value mismatch exposed by actual SOURCE run 122
(run 51438742072, job 158950278443, commit 42bd7cebb77807cb5e3837c93cba91af1a76e399).
That run remains failed. Its complete terminal is retained by immutable blob
fd54a380322f051b3a9310b1ff3ff9f2e0c1937c. Its capture is
continuation/actual_collector_terminal_recovery_v1/logical-tracked-owner-source/42bd7cebb77807cb5e3837c93cba91af1a76e399/capture.json
(blob fe59b08dc5d3c8808354f0be78bc225baade46c4).
The combined 2357231-byte report and 1563857-byte tracked report were emitted
as INDEX_ONLY records; their bodies were not downloaded during this repair.

## Failure and change

The complete original frontend's nested metadata producer returns builtin tuple
values for shape and strides. Its positive method controls include those values
in their action results. The composition checker previously stored those
results unchanged. The retained strict writer requires both exact file bytes
and decode(saved) == value. JSON arrays decode to lists, so an unmodified
tuple-valued report does not satisfy the value equality.

The explicit action-detail boundary now copies report values into the JSON
domain. It converts exact builtin tuples to lists and records every conversion
with its full typed path and length. It retains primitive values and the
producer object. It rejects non-string object keys, unsupported object types,
nonfinite floats, and cyclic containers. Existing source methods, the Runtime,
the qualifier, the HIA units, their fixture replies, and their named control
populations remain unchanged.

The strict writer and all 12 original custody regions are retained byte for
byte, including the original value equality. Of the original 25 top-level
definition regions, 22 are unchanged. The three changed regions are
record_control, validate_complete_report, and main. Two report-boundary
functions are added. Complete forward and inverse literal routes are retained
for the checker, the stopped emitter wrapper, and the workflow.

## Seven additional actual SOURCE controls

The new controls must run in the same isolated CPython 3.12 process as the
original method and composition controls. They extract and execute the
original frontend's full nested metadata function from its actual fixed source.

1. Reproduce the original tuple-valued producer and require the unchanged
   strict writer to reject its JSON value readback.
2. Apply the explicit boundary, preserve the original producer value, and
   require complete physical and value readback through that same writer.
3. Call the actual record_control function and read back its complete record.
4. Reject four non-string object-key kinds.
5. Reject bytes, sets, paths, and arbitrary objects.
6. Reject NaN and both infinities.
7. Reject list and dictionary cycles.

The seven complete control rows are saved in a separate small report, read
back again at both final report gates, and emitted as the new whole-file role
logical-tracked-report-json-boundary-controls. The original bounded emitter
implementation and its 2 MiB console limit remain unchanged. The original
eight emission roles remain in their original relative order; the new role
precedes them. Full raw files remain in the original hidden-file artifact.

## Source closure and execution scope

The fixture retains the complete original first 601 rows. Of its 678 original
file rows, only the checker and stopped wrapper bindings change, at positions
674 and 675. One complete source derivation is appended. The resulting fixture
has 679 fixed files and 270 Python files. Both workflow trigger and exact sparse
checkout have the same 681 paths: all 679 inputs, the fixture, and the workflow.

The original 322 method controls, 18 composition controls, 3 package imports,
2 physical-source controls, 2 original bounded-emitter controls, and all
tracked-source controls remain required. Seven report-boundary controls are
additional. The final gate also requires a positive observed tuple-field count
from the actual inherited method controls.

The original 600-second child limit, 30-second forced-cleanup allowance,
isolated no-site/no-bytecode flags, original failure preservation, and complete
artifact behavior are retained.

This hosted authoring stage checked complete source bodies, immutable
identities, literal forward/inverse routes, original-region preservation, and
the complete fixed Git-tree path closure. It did not execute Python, HIA,
native tensor code, or Torch. A new actual SOURCE workflow result and complete
readback are required. The Runtime constructor and qualifier remain HELD.
Native admission, numerical qualification, full-PyTorch qualification, and
registry/VERIFIERS changes are not granted by this candidate.

## Publication

Only the root agent may update the continuation ref. READY-source-repair.json
provides four exact existing-path replacements and four new payload paths,
plus its own new path. Existing-path updates require the recorded old blob
identities. The complete original failed version remains available at its
original commit and in the derivation bodies.
