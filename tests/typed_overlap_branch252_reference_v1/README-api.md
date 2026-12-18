# Pure branch252 reference reader

The fixed API is `verify(report, population)`. It returns the original `report["cases"]` list after checking every one of the 252 rows and all three backward observations per row. It neither rewrites nor synthesizes report observations.

The complete CLI reader remains unchanged at `read-report.py`, fixed in commit `b65c5aff15c9b64a990b62940dc75a4be221053a`. The API keeps its first 16,278 bytes and every one of its 13 helper bodies byte for byte. The original complete report predicates are transferred with indentation only. Its population argument is fixed by a canonical whole-content hash; JSON object key order is immaterial.

The caller must bind the original producer, the complete actual report bytes and SHA256, and the original process receipt including its exit, both stream EOFs, timeout and resource observations. This in-memory reader cannot establish the current physical interpreter, wheel, process or environment identity. Its original per-row checks retain None states, all actual held gradients, all Tensor, data-pointer and StorageImpl identity matrices, physical words, layouts, Versions, hooks, clear observations and unchanged inputs.

The source-contract review ran successfully on the complete fixed source. It checked full helper bodies and ASTs, the complete pre-main prefix and header, and the API's 12-function call closure. That closure contains no file or process calls. The original CLI's archival I/O helpers remain present but are unreachable from verify.

No actual branch252 reference report was available at this publication. The source review did not import Torch, execute HIA/native code or grant numerical qualification. Earlier review attempts that encountered missing files during environment replacement remain recorded separately in the execution record.
