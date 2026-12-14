# Actual independent EOF repair: run 49377332592

[Run 49377332592](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49377332592), job 151966211794, attempt 1, completed successfully at exact head `c8bfdf99372c25cf42a8c0e598dcbc871ef098cf`.

The repaired `proc_text` reads until an actual empty read while keeping the original size bound. Two new Python processes read complete maps (8815 and 8766 bytes); each required three non-empty reads plus EOF. All ten proc/sys reads reached EOF, and the complete compatibility dictionaries are equal. Their SHA256 is `5fc2bb3a1078ca0593962908a83c8d5ba091b04b376d15000a65b90010c71559`.

The complete original run/job API responses, job log, 29 new file bodies and 54-entry member manifest are preserved here. ROOT independently replayed the full receiver in 5954 ms and obtained the exact 793-byte expected result. The 29 new bodies total 1,267,535 bytes; all 54 members total 4,521,779 bytes. The other 25 original bodies remain bound to the fixed artifact already preserved by the repair source. [master.json](master.json) describes their exact reconstruction and the receiver invocation; [ROOT-readback.json](ROOT-readback.json) records the independent replay.

This job did not execute SOURCE, cold compilation, a Tensor command, Torch, or the produced application. Original product run 49344264769 remains failure. The new [production adapter](../../tools/ci/own1565_source_cold_v3_eof_v1/README.md) reuses the exact verified reader and complete observed environment; its new execution must establish its own result.

The old 20-file production adapter remains intact. A new 23-leaf adapter/workflow carries 12 complete module inverses, two complete actual environment bodies and nine explicit workflow substitutions. ROOT checked every inverse, all eight unchanged large inputs, exact equality to the previously executed EOF reader, and exact equality of the two new baseline bodies to the replayed original CI. The original 261 SOURCE inputs, nine cold inputs, full HIA source, 30-object build, link and resource gates remain unchanged.
