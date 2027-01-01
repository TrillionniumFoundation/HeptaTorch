# Strict-source elapsed clock repair

The original v2 main stores time.monotonic() in start, then assigns the export-list byte offset to start in the same function. The final elapsed_seconds expression therefore subtracts a byte offset. This explains why that telemetry can be negative or far outside the enclosing preparation duration; no historical elapsed value is reconstructed or overwritten.

The v3 repair changes exactly the three start identifiers on the export-offset line to export_start. The complete before/after source and exact inverse are included. Every source predicate, refusal, call, input and 120 CPU / 180 wall / 2 GiB source-check budget remains byte-identical outside that line. The caller must adopt the new complete v3 pin explicitly; this delivery does not silently mutate any prior fixed caller.

Actual test job 1a2cfbfd3e8-17916-413 initially returned launch_unknown and owner_unknown. Its later original status resolves the same job to exit 0, no timeout, durable complete 259-byte stdout and zero-byte stderr, both EOF. The failed early file/read requests are retained. No second launch was made.

The actual Python check parses and compiles both entire controls, verifies the whole AST inverse and unique repaired timer assignment, then executes the actual extracted timing/export/final statements for 24 synthetic clock/export-offset combinations. All export bytes remain identical, repaired elapsed equals the synthetic elapsed, and the old negative/oversized failures are reproduced. Actual test wall 0.033318224999675294 s and CPU 0.032993635 s. This is a pure exact-statement test; the complete strict-source main, models and native executable were not run.
