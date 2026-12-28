# Tracked complex-to-real public cast dispatch candidate

The current c6d8 / 26509ccc endpoint accepts ordinary complex64/complex128 leaf metadata in both clients. The fresh [diagnostic](../../../validation/r47-current265-complex-leaf-diagnostic-v1/actual-v1/REPORT.json) executed 16 observations in 1.5168273439921904 seconds with two native processes: zero initial metadata failures and eight tracked complex-to-float32 failures (NativeError 5). These observations are distinct from the older b816 full3043 failures.

This candidate changes exactly two selector expressions in the complete `cast_public_to_copy_r48_v1` HIA body. Tracked complex64/complex128 sources may select the existing float32, float64, float16, bfloat16 and four FP8 paths. Rank-four channels-last requests enter the existing exact format/rank check. The body grows from 173 to 175 assignment instructions without new calls or blocks. Complex32 source admission, integer conversions and the existing graph validation, allocation, numerical copying, recording and backward bodies retain their original text. Both whole bodies and the reversible two-edit relation are included.

This publication records the implemented candidate and its actual before-state diagnosis. The original-VM dispatch component is pending; numerical conversion, repeated backward, complete SOURCE, original65 construction and native qualification for the changed body remain open. This candidate is not substituted into an already-qualified image.

## Executed selector component

The [complete model result](../../../validation/r47-complex-real-public-dispatch-component-v1/README.md) now records 25,920 combinations, 12 boundaries and six detected mutations, completed in 7.643171502 seconds. The complete public HIA function executes through its first selected/legacy route using explicit synthetic descriptor contracts. Actual numerical conversion, repeated backward, full SOURCE, construction and native after-image acceptance remain open.
