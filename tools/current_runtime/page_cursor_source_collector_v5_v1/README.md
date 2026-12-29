# Genuine current47 SOURCE collector: first actual failure retained

The thin driver calls the unchanged 13,152-byte collector exactly once against the genuine completed SOURCE-v5 records. It reuses the full original nine-field stable reader and the original NoEffects guard. Root independently verifies the complete three-edit driver inverse, all four complete original helper spans, two metadata bindings to the successful SOURCE, and all eight installed control identities.

## Actual result

Job `1a2c28c750b-49c7-17d69` exits 2 without timeout. Its output is complete and durable, with 289 stdout bytes, empty stderr and both EOFs. The full 57,537-byte failure record is included. Collection takes 2.776682496 seconds under 15-second CPU / 30-second alarm / 35-second outer / 512-MiB limits. It performs 79 tracked reads and one collector invocation; the original guard records no side-effect attempts or captured output.

The existing binder's recursive reference discovery encounters a `path` / `bytes` / `sha256` record inside `archive_handoff` and treats it as a physical file identity. Its strict absolute-path validation correctly rejects that record. The archive schema and the offending record require precise classification before the collector can proceed. This failure remains open; no ready binding request or successful original32 result is claimed.

The previously completed [full SOURCE admission](../page_cursor_ai_source_v5_actual/README.md) is unchanged. This collector does not rerun SOURCE, compile code, execute the native image, or run the full binder. `actual/FAILURE.json` preserves the complete original traceback and read ledger for the subsequent repair.
