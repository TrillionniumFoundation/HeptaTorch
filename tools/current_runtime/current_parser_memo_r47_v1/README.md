# Original parser memo controls

This increment checks a bounded, call-local reuse layer around the unchanged original HIA source parser. It preserves the original parser and physical gate bytes. The actual diagnostic passed on job `1a2c1053920-49c7-13d24` with exit code 0 and no timeout.

## Complete actual population

The diagnostic performs 65 complete original reference parses, then 65 actual misses and 130 complete-result reuse calls in a fresh scope. It compares all eight parser return fields and checks caller mutation isolation and newly allocated mutable containers. The 65 inputs comprise the current aggregate and the original 64 compilation units, representing 4,461 aggregate functions and 4,489 unit function instances. All 110 source-map entries are bound; this diagnostic reads and parses the 65 selected source inputs.

All 28 controls pass: 20 dependency-change controls, three key/error controls, and five scope-lifecycle controls. Failed parses are not cached. Scope state is never seeded from a previous run, and the original callable is restored after normal and exceptional exits.

The actual run uses 6.301515503 wall seconds, 4.664290928 CPU seconds and 107,472 KiB maximum RSS. The original budget remains 15 CPU seconds, 30 wall seconds and 512 MiB.

## Complete code identity

The prior v3 diagnostic exited 1 before its parser population because default marshal encoding depended on code-object reference binding. The complete failed process is preserved in `RAW_MCP_1a2c0fb8503-49c7-13c02.json`.

The repaired guard compares all 21 public recursive code fields and the complete protocol-2 encoding for each guarded function. The diagnostic retains all 18 complete serialized byte arrays for `parse_source`, `signature` and `require`: actual/expected default encoding before binding, after binding, and protocol-2 encoding. Independent review decodes every array and checks its complete length and SHA-256. The parser's default pre-binding difference consists of 21 bytes; its complete default encoding becomes equal after equivalent function binding. All recursive code-field pairs and protocol-2 byte pairs are equal. Dependency, globals, regular-expression and built-in guards remain enforced.

`WHOLE_MEMO_INVERSE.v3.json` preserves all seven exact changes from the original memo module, and `WHOLE_DRIVER_INVERSE.v4.json` preserves all six driver changes. Both complete forward and reverse reconstructions pass.

## Files and scope

- `PARSE_SOURCE_MEMO.v3.py`, `RUN_PARSER_MEMO_CONTROLS.v4.py`, the request, launch and scope contract contain the exact executed controls.
- `REPORT.json` and `COMPLETE_PARSER_MEMO_CONTROL_PROOF.json` retain the complete actual result and every population/control record.
- `COMPLETE_CODE_IDENTITY_DIAGNOSTIC.json` contains the full 1,907,396-byte code diagnostic.
- `INDEPENDENT_WHOLE_ARTIFACT_REVIEW.json` and `ROOT_REVIEW.json` record independent complete-byte reviews.
- Both raw MCP bundles preserve original launch/status/stream text, including exact 64-bit values, complete stdout and complete stderr.
- Delivery ledgers and both full H readback receipts retain create-only materialization and original full-file verification.
- `PUBLICATION_LEDGER.json` identifies every immutable source blob and the preceding controls.

The terminal status is `PASS_ORIGINAL_PARSER_MEMO_CONTROLS_ONLY`. This diagnostic executes no physical gate, native image or full SOURCE admission. The separately executed full static check still reaches its original 60-second CPU limit during semantic construction after the physical gate. Its profiling and the full SOURCE run continue independently.
