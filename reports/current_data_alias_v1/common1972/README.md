# Original fixed three .data cases on common1972

Status: **PASS_CURRENT_FIXED3_DATA_ALIAS_AND_COMPLETE_PHYSICAL_REPLAY**.

This is a new actual execution against the common1972 image, with a newly collected private Torch reference. No historical native PASS receipt was substituted. The frozen data-alias test package and original numeric, alias, Version, lifetime, and Owner predicates were unchanged.

## Executed coverage

| Observation | Actual denominator |
| --- | ---: |
| Original fixed cases | 3 |
| Actual native children | 3 |
| Data aliases | 6 |
| Fill operations | 12 |
| Releases | 9 |
| Protocol frames | 240 |
| Original semantic checks | 1,110 |
| Reference snapshots | 48 |
| Reference fields | 672 |

All three original Half, BFloat16, and Float64 cases executed. Full saved wire streams and Owner blocks were then replayed through the original semantic predicates: all 240 frames and 1,110 checks were consumed, with zero new children during replay. Recorded child identity fields belong to the prior actual native executions.

The reference collector executed the original reference producer with the new private Torch 2.15.0+cpu installation. Both complete custody scans passed: 12,567 immutable wheel members, 17,472 installed files, and 4,904 Python/support files. The complete before/after trees were equal. The 18,082 observation bytes have SHA256 `670e67e563f771746f15d97ffe37ae0154a163ac0e4562c5de2c77df9272ceaf`.

## Exact current image and gate

- Repository checkout: `9417890f015a84467737e4565abf0b009487eeeb`.
- Source SHA256: `958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a`.
- Native ELF SHA256: `e14f453f038d1eefac99f7f2f0ed2260a622b1ae782400106e6a5943743e5ae9`.
- Current build reader: `tests/rankn_adview_common_v1/build_binding.py`, SHA256 `d877a17477bd8f268bfcdb31e03127f327934d6cbf537e2c11c2bce54bc336fd`.
- Fixed3 reference job: `1a274d6fa3b-10ced-19645`.
- Actual native and complete replay job: `1a274dac2d6-10ced-196c5`.

Both process receipts record terminal exit 0, complete durable output, no truncation, and empty stderr. The complete current build admission is retained inside the full native report; this evidence does not depend on accepting an old native receipt.

## Complete retained evidence

`complete-record.tar.gz` contains all 157 original evidence files (10,154,877 uncompressed bytes), plus the complete per-file manifest. It includes the fresh reference output directory, every actual native and replay record, staged producer sources, whole Owner/wire data, and actual outer runtime SDK receipts. No file sampling or truncated logs were used.

- Archive bytes: 1,359,341.
- Archive SHA256: `07358e19caa24c26b422b273081a82bb89760b819f3c5e6259751d1a24eb4185`.
- Archive Git blob: `b63ac5c5a54990e0e949081e9e3bd5b15be5bf4e`.

The blob identity was computed from the complete archive on the execution host and checked against the object accepted by GitHub after bounded transport. `complete-evidence-files.json` lists every retained file's bytes and SHA256. Separate full native/reference reports and original outer receipts are provided for review.

Reproduction uses `tests/current_data_alias_v1/collect.py` and `qualify.py` with a fresh copied private installation and an explicit current build admission. The exact executed argv and all fresh producer inputs are in the retained reports and runtime receipts.

## Scope still open

This closes only the original fixed three data-alias cases on this exact current image. Integration of the larger original 47/48 entrances is not claimed, and full PyTorch rewrite completion remains false. No HIA production source repair was required by this run.
