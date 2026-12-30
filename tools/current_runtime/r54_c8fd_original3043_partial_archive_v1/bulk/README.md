# Bounded transport of the complete failed-native archive

Current checkpoint: **12 / 2,979 pages**, **1 / 262 complete original parts**, and **552960 decoded payload bytes read**. The remaining tail is durably retained with its own whole-file identity. The complete 137,235,763-byte payload has not yet been transported or independently hashed.

Each batch reads at most four fixed 61,440-byte encoded page files with a 256-KiB response limit. It preserves the exact raw MCP response, verifies each whole page and decoded chunk, and reconstructs an original 524,288-byte part only after comparing the complete part and JSON envelope with the already frozen transport index. Every complete response, part, tail and checkpoint is immutable in Git and read back in full before progress advances.

The reader defers H reads whenever a source/compiler/native job holds the root execution window. It never reruns the failed native job, starts a model, modifies H data, raises a runtime budget or changes native qualification. The pure verifier passed the first four real pages and rejected changed bytes, a substituted path, a missing EOF and an inconsistent cursor. The first full reconstructed part exactly matches the original archive envelope.

Use `LATEST_CHECKPOINT.json` for the explicit next page/part and the Git identity of its required unfinished tail. Earlier checkpoints link to their complete predecessors. Final whole-payload verification is still pending.
