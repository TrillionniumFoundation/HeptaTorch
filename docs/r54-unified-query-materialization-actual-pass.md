# Unified Query controls: actual materialization

The unified 110-input source endpoint now has the complete Query controls deployed on the execution host. This checkpoint records the exact production materializer, all 26 preparation files, the create-only bootstrap writes, and the actual execution records.

## Actual result

The durable job `1a2c7d0b191-49c7-24c1c` exited 0 without a timeout. Both streams reached durable EOF (647 stdout bytes, 0 stderr bytes). `MATERIALIZATION_REPORT.json` is 43,624 bytes with SHA-256 `53772a566341c385db54bf3ebb1d42145a9574d32c938905fc5fb489ea3c6d0d`.

All 27 output files were completely reread by the production materializer. Eight Python files passed complete AST/compile checks. All 31 input records are retained with their original, lossless physical metadata. The resulting 18,257-byte `QUERY_ASSET_UNIT_BINDING.json` exactly matches the prepared bytes, SHA-256 `d6793c3bd27b35d998cd2c3a9cafcb5acde2e8f5f8c8e72f2c0a6e9bccd6a450`.

The controller used its original 15 CPU-second / 30-second alarm limits, within the original 35-second, 512 MiB, nice-19 outer launch. Actual controller CPU was 0.068171748 seconds; elapsed time was 0.088812995 seconds; maximum RSS was 36,104 KiB. Full text transformations and metadata relations are retained; the cumulative integration, task, and model inverse chains contain 36, 18, and 3 edits respectively. The root independently verified all direct materializer, integration, task, factory and model inverses and the complete request, launch and binding relations.

## Integration scope

This supplies the actual Query materialization dependency for the full unified SOURCE run. The materializer did not execute the semantic model, SOURCE, or a native qualification. Its recorded `full_SOURCE_admission` remains null. The original Query populations and resource limits remain in force for the next integration stage.

All artifacts live under `tools/current_runtime/r54_unified_query_inputs_v1`. Original MCP responses, including the four create-only bootstrap writes, are preserved under `actual/`. Repository-wide PyTorch parity and final native qualification remain open.
