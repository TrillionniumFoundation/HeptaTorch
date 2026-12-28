# Preserved FP8 repeat failures and actual diagnostic reader

This increment keeps both incomplete repeat attempts and the fixes to the Python lexical-control identity checks. The primary archive is the sibling `r47-fp8-repeat-v8-v9-and-lexical-diagnostics-v1` directory. Its 74-file exact membership is unchanged, so its default `VERIFY.py` continues to work.

V8 exited 1 before starting the four-case target because marshal byte encoding changed after Python executed the original code. All recursively typed code fields remained equal. The replacement guard preserves all constructor fields, constant types and float bits, line tables, exception tables, names, positions and code-object identities. All 18 deliberate field mutations are retained alongside the original 42 paths and six lexical mutations.

V9 passed that identity boundary, completed cases 1386 and 1584 with 74 negative controls and four helper mutations, then terminated with signal 9. Original wait4 records report 29.550573 seconds of user CPU and 0.478041 seconds of system CPU under the original 30-second CPU limit. Its four-case repeat result remains incomplete. No full repeat, SOURCE or native qualification is granted.

The primary archive includes exact original inputs, complete launch arguments, observed budgets, output, failure records, two full diagnostic reports in lossless archives, all control inverses and raw integer nanoseconds. This directory keeps the 16 actual preparation/reader records and the root review without adding files inside the primary archive's strict membership.

The unchanged default reader actually exited 0 on CPython 3.12.3 under 10 CPU seconds / 512 MiB / a 60-second alarm. It checks the archive, original run records, complete code metadata and preserved diagnostics. It does not rerun the semantic models. Run it from the primary archive with `python3 -I -S -B VERIFY.py` using that recorded Python version.

The successful first Owner/protocol increment at `9cba4c999aa90cf1fe3a8eb5b61885cc6b5dc077` keeps its original scope. Optimizing the complete repeat execution remains active work.
