# First current original32 attempt: preparation failure at control 14

The first current c8fd original32 attempt exits **2** without timeout after **100.524590164 seconds** and **98.26195012 CPU seconds**. It executes **14 controls**, passes the first **13**, and stops at control 14. It does not qualify the complete original32 population or original3043.

## Actual failure

Control 14, the original canonical endpoint rename test, records `prepared=false`, `returned_binding=false`, `expected_refusal_matched=false`, and `actual_binder_rejection=null`. The actual exception is **`PreparationError: ambiguous dependent identity`**, with the recorded path `execute -> prepare_case -> rebind -> put -> need`.

The failure occurs while preparing the mutated input. The original SOURCE endpoint-domain rejection has not run for this control. A same-byte copy was entered through the general rename machinery, which rewrites dependent path and pin references. The correction is tracked separately: construct an additional copy for this control while keeping the original locator readable, then change its SOURCE-contract endpoint row. The original SOURCE binder, stage predicates, other controls and original case 26 rename behavior remain unchanged.

## Complete retained run

This package retains all **50 original preparation and ready-package files**, both create-only installation reports and original process responses, the actual original32 launch/start/status/streams, and the full **901,762-byte** caller report with all fourteen original report transport pages. The earlier ready-installation SSH read failure remains verbatim with its successful same-job recovery.

The complete **3,326,509 compressed bytes** and **5,447,230 decoded bytes** of the failed result are retained in `archive/`: seven exact compressed parts, all **51 original MCP responses**, strict decoder helpers, all fourteen original control records, the exact control-14 record and original embedded genuine-positive result. The full result also preserves all thirteen completed mutation envelopes and the entire unchanged **9,232-byte** original plan. The archival extractor's first failed implementation and complete correction inverse remain separate archival history.

Root independently reconstructs the compressed bytes through both the seven parts and the 51 MCP responses, compares every byte, verifies whole SHA-256, checks strict zlib extent/Adler32/UTF-8, and parses complete JSON without rounding large integers. Extracted control and positive records match their exact original spans. [ROOT_ARTIFACT_REVIEW.json](ROOT_ARTIFACT_REVIEW.json) records these checks; [archive/LEDGER.json](archive/LEDGER.json) locates every archive member.

## Unchanged acceptance boundary

The original **32 controls**, refusal predicates and **900 CPU / 1,200 alarm / 1,210 outer seconds / 2 GiB** caller budget remain unchanged. The underlying SOURCE budget remains **180 seconds / 2 GiB**. The correction requires a fresh complete 32-control execution. Current original3043 and whole-project **HOLD** remain open.
