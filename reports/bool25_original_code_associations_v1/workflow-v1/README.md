# Bool25 original CPython code associations

This workflow is a concrete execution entry for the twelve unchanged source and report files prepared in the original compile-only package. Its push event checks out the triggering commit, verifies every whole file, requires system CPython 3.12.3 with isolation/no-site/no-bytecode and optimize=0, and invokes the original compile_associations.py CLI. It compiles all four fixed original sources without importing or executing them.

The default run compares only three stored historical CodeType maps. The fourth supervisor map and the duplicated outer helper map require the exact 68,518,546-byte original application/report.json, SHA256 b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb. The workflow does not fetch or substitute that report. A future separately bound invocation may use the existing --outer-report option.

Complete source-admission and association result JSON, including failures, are retained in the artifact. An always step additionally exports both entire ASCII report files as contiguous 8,192-character chunks with full identities, ordinal, count and offsets; no fields are removed. The unchanged association program retains its 8 MiB report limit. The export admits at most 1 MiB source proof plus 8 MiB result and rereads complete bytes.

No original application, archived module, Torch, HIA, or native image is executed. Existing finite Bool116 semantics are not replayed. Neither a successful workflow nor four source associations alone grants outer Owner, wheel/snapshot or full-application qualification. The hosted review ran only JavaScript construction/readback checks; actual CPython results remain pending.
