# Copy and phase64: actual semantic construction and complete Owner134 execution

This checkpoint validates the physical 4,470-function copy/phase64 endpoint with the 196,379-byte copy-corrected client. Its physical runtime is 15,711,275 bytes, SHA256 `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`, and its source index is `7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f`. Qualification of the merged 199,374-byte matching-plus-copy client is a separate pending combined execution.

## Complete semantic construction

Actual job `1a2c71dcc5c-49c7-22b36` completed with exit 0, no timeout, durable terminal publication, and complete stdout and stderr. It took 40.881104268017225 seconds wall time and 40.749174219 seconds CPU, with peak RSS 620,072 KiB, under the retained 60-second CPU / 90-second alarm / 95-second outer / 2 GiB limits.

The complete original derivation callable, all 33 projections, both original 64-unit source parses, all 14 limits, all 4,470 ABIs and the full call graph were actually checked. The construction read 357 stable inputs twice, for 714 whole reads. All original and prior small-integer inputs remain included. The only two changed physical functions are the explicit copy-command version handling and the Hardswish phase64 wrapper; the remaining 4,468 bodies and calls are retained. Original closure bodies and their 395/666/367 function populations remain intact.

| Quantity | Physical source | Semantic source |
| --- | ---: | ---: |
| Functions | 4,470 | 4,470 |
| Blocks | 44,359 | 44,452 |
| Instructions | 211,317 | 211,645 |

The output semantic source is 15,727,498 bytes, SHA256 `d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12`. The complete Owner union is 4,894,889 bytes, SHA256 `d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d`, containing 134 Owner functions and the original 14 helpers. The actual report is 177,579 bytes, SHA256 `74667c15af108caea2cd0ca8c950695da408c7fcd127780aa06ba811ad20a863`.

Twenty-four negative controls passed: all eight original C8fd controls, eight previous small-integer controls, and eight current physical-source controls. The actual complete source relation is 40,548,158 decoded bytes and the actual complete negative-control evidence is 2,144,407 decoded bytes. Their large compressed payload archive is tracked separately; this checkpoint includes the complete construction report, its original paged reads from the Owner preparation archive, the handoff, and all prepared source/controller inverses.

## Complete actual Owner134 model

Job `1a2c735b320-49c7-22ebf` passed with exit 0, no timeout, durable terminal publication, and full stdout/stderr. It actually executed the unmodified complete original Owner model, including 328 helpers, the original fixtures, and the original six-argument verification call. The original 115-second CPU, 120-second alarm and 2 GiB limits remain; the explicit outer bound is 125 seconds.

Actual wall time was 60.796944126 seconds, CPU time 60.634635375 seconds, and maximum RSS 721,376 KiB. The entire current134-to-prior132 result comparison has exactly four differing paths:

- `/full_function_inverses/hardswish_inplace_phase64_r46_v1`
- `/full_function_inverses/rankn_to_copy_command`
- `/spec/bytes`
- `/spec/sha256`

All other functional, call, step, memory, and lifetime fields are identical. The complete report is 21,322 bytes, SHA256 `04fed84fee7bf011d4028859d4e665e79e700620cd5e12d39b462c80d556bb4b`. Its status is `PASS_ORIGINAL_COMPLETE_OWNER_COPY_PHASE64_UNION_DIAGNOSTIC_ONLY`. This is an actual complete model execution for this endpoint; full combined SOURCE and native numerical qualification remain separate requirements.

The prepared controller includes 14 direct whole-text inverse steps and 25 cumulative inverse steps back to the complete earlier controller. Root replayed both complete inverse chains before execution. Directory creation, all three atomic create-only writes and their full file information, actual launch arguments, and original process responses are preserved without overwriting earlier runs.

## Complete previous Owner132 returned-result archive

The separate `r54_smallint_owner132_actual_v1/` directory now includes all 34 complete archive files and its original ledger. It retains all 22 original host read responses, the full 3,032,945-byte returned result, and the bidirectional reconstruction of the full earlier 3,032,256-byte result. Its independent review covers 328 helpers, 259 stable inputs and 518 reads, with all four permitted result differences checked. This archive belongs to the previous small-integer endpoint. The remaining separate source/union transport archive is not represented as included here.

## Files and remaining work

The prepared construction and its root execution records are under `tools/current_runtime/r54_copy_phase64_semantic_v1/`; the full Owner134 preparation and actual execution records are under `tools/current_runtime/r54_copy_phase64_owner134_v1/`. Both directories include all 23 preparation files and their original ledgers. The older returned-result archive is under `tools/current_runtime/r54_smallint_owner132_actual_v1/`.

The next native blocker is the original 24 MiB address-space resource test: the already built image reserves a fixed 8 MiB startup stack despite a verified 468,320-byte requirement. A source-level HIA linker repair and fresh build are being prepared while retaining the original resource limit, stack upper bound, protection pages, numerical comparisons, and all rejection controls. The matching and copy client composition also requires a fresh combined SOURCE execution. Full PyTorch rewrite completion is not inferred from these scoped passes.
