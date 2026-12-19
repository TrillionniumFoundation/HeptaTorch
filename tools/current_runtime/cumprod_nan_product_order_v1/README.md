# Cumprod first-zero gradient product order

This package changes one instruction in the complete `cumprodad3845_lane` function. The original and successor are both 4,863 bytes. All other 17 functions in the private scan mathematics module remain byte-identical. The outer VJP, Saved checks, graph semantics, allocation and integer/forward operators are unchanged.

The fixed 480-case diagnostic exposed first-gradient differences only in cumprod cases 95 (F32) and 207 (F64). Each has 14 NaN-payload words. A complete HIA lane interpreter reproduces the original native words exactly for both cases. Reversing the operands of the final multiply after the sum makes those two results byte-identical to their frozen Torch reference. Running both module versions across all 240 cumprod inputs changes only these 28 words; the remaining 238 interpreted results are identical. Input/output/seed arrays are checked unchanged after each interpretation.

The change preserves the prefix-output NaN when both operands are NaNs. It neither normalizes NaNs nor changes any expected word. The exact fixed runtime observation, alongside the upstream operation sequence, is the basis for this behavior; C++ does not provide a portable payload-priority guarantee on its own.

## Validation boundary

The V8 complete-function forward/reverse proof, six malformed-source controls, and all 240 source-model executions passed. The original diagnostic image still has 32 units and failed the production 31-unit gate. The new Python source checker, original HIA compiler, full source/capacity checks, new native image and full 480-case replay are PREPARED/PENDING. This package does not grant numerical, lifecycle or production qualification.

## Reproduction

Run `python3 source-package/source_check.py` for the focused whole-function checks. Run `node replay-model.mjs ORIGINAL_DIAGNOSTIC_JSON NEW_OUTPUT_JSON` for the 240-case source-model replay; the original complete diagnostic is pinned in `diagnostic-input.json` and remains in the prior immutable evidence package.

To graft the one body into an explicitly identified full parent, use `python3 source-package/apply.py --parent PARENT --parent-sha256 SHA --parent-functions COUNT --output NEW_DIRECTORY`. This requires the entire original target body and proves that replacing the successor body reverses the complete aggregate byte-for-byte. It does not substitute for the original parser/SSA/ABI/DAG/capacity/native gates.
