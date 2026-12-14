# Native F16/BF16 classifications

Opcodes 179/180 implement isnan, isinf, isfinite, signbit, isposinf and isneginf for existing dtype 5/6. HIA uses exact 16-bit words and two-byte layout ordering, with independent Bool output ownership. The complete 1616-function source adds 23 functions, keeps 1592 parent bodies unchanged and verifies the entire parent inverse.

Two actual 31-object cold builds, 714 cases / 4284 calls / 819048 Bool results, all eleven fixed-Torch output fields, full raw/Owner replay, 106 refusals, 60 retained-view calls and 12 real OOM/recovery controls pass. Every 16-bit pattern per dtype is covered. See [the exact qualification and reproduction](../../../tests/rankn_half_classify_v1/README.md).

This finite CPU/no-AD qualification belongs to the actual image in profile.json. Other operators, full original35/F64, dtype promotion, accelerators and whole PyTorch require separate acceptance. Parent runtime results are not inherited.
