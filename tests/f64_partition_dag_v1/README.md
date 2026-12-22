# F64 native selection and partition tests

`run_selection.py` qualifies logical select/narrow VJPs, retained overlapping
intermediate gradients, shared split/chunk backward assembly, independent
tensor_split behavior, repeated backward, public computed-parent release,
signed-zero assembly, native transactional guards and the existing 16-node
DAG boundary. It compares raw bytes, geometry and observable Version counters
against the pinned torch 2.15.0+cpu wheel. Every native session records complete
request/response frames, EOF status and native audits.

The v4 evidence is in `evidence/peer-selection-v4`. The selection suite passed
234/234 observations in 33 sessions; the preserved original lifecycle suite
passed 76/76 in 34 sessions. A repeated selection run after adding the wire-opcode
CLI option also passed 234/234 and is the frozen runner/client evidence. This
repeat is not double-counted in the 310 distinct observations or 67 sessions.

`transport-client-and-runners.tar.gz` contains all final transport frames,
the exact tested standalone Python client and both exact runners. Every member
was independently read back and byte-verified; `archive-manifest.json` records
its SHA-256 and all member hashes. Small summaries, observations, per-session
transport receipts, native build, source composition, ELF relocation census and
complete source inverse reports are also stored separately.

The `superseded/` records preserve the retained-gradient counterexample and the
relocation, reshape-seed, Version and audit failures encountered before v4.
The reshape-alias seed restriction remains open; directly shaped seeds in the
passing tests do not establish closure. The capsule's scope is tracked F64,
rank <=4, <=256 elements and a complete <=16-node native DAG.

`run.py` is the earlier independent DAG capsule's targeted runner. Its historical
56/60 result is distinct from the canonical peer selection qualification.
See `tools/current_runtime/f64_partition_dag_v1/peer_selection/README.md` for
reproduction and the standalone 60134 versus canonical 61134 protocol distinction.
