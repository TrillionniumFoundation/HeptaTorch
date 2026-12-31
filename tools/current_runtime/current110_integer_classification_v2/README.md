# Current110 integer classification binding and original model replay

The current production aggregate `38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6` already contains the two exact integer-classification candidate functions prepared in [the historical source model](../r54_smallint_classify_candidate_v1/README.md). Its old `8dda68d…` baseline is historical. The current blocker is qualification of the original three-classifier populations on the current endpoint.

## Current implementation

The entire `rankn_typed_classify_common_tensor` body is 6,566 bytes / `40449c81f2ac25f105c2bf7ee47196fe6659646d460c88dfb020d7fd8702101c`. The entire `rankn_typed_classify_layout` body is 2,338 bytes / `0279990e61eb2fb4ed3420c491be89e8e980581e2f79ade9a41bf78a6afda219`. Both match the prepared after-bodies byte for byte. The other twenty complete original model dependencies also match current source exactly.

This binding covers all 110 source files / 32,967,803 bytes, canonical PROFILE, the complete aggregate and all 4,470 function signatures. The current source was restored from the complete successful capacity-application artifact, with its original ZIP identity and each member checked before use. `RECOVERY_REPORT.json` preserves that actual recovery.

## Actual unchanged model replay

Root executed all seven original model groups against the historical before-bodies and the exact current bodies. The original model programs, full inputs, complete source inverses and previous complete proof are retained under `prior/`. The new wrapper binds the current source explicitly instead of invoking the old aggregate-source locator.

| Original model group | Actual checked scope |
| --- | --- |
| Admission | 2,646 cases, including all 1,734 unchanged legacy cases |
| Layout | 171 cases |
| Integer payload independence | Twelve complete integer payload paths |
| Dtype reads | Twenty-one cases |
| Allocation and error cuts | Thirty-six complete suffix cases |
| Actual HIA byte fill | 108 cases |
| Semantic mutation controls | Fourteen rejected mutants |

The entire 2,132,016-byte recomputed proof equals the original proof byte for byte: SHA256 `738134e354e3b357632dc7576555aa4bdd8fc6500a8b0fd6a5e6e805d3869b0e`. The actual model process completed in 2.573 seconds; model execution took 2.418 seconds / 2.401 CPU seconds and 94,532 KiB peak RSS. It exited zero with empty stderr. All complete source and control inputs were checked again after execution.

Run the same binding and bounded models from a repository checkout, using a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/current110_integer_classification_v2/VERIFY_CURRENT_CLASSIFICATION.py --source runtime/current110 --prior tools/current_runtime/current110_integer_classification_v2/prior --output /tmp/heptatorch-classification-recheck
```

The original 90-second CPU, 120-second alarm and 2 GiB address-space limits remain in the wrapper. The process record, complete current body bindings and actual result are preserved alongside it.

## Remaining qualification

No native or Torch process was started by this model replay. Original731 means 731 inputs / 2,193 calls to `isnan`, `isinf` and `isfinite`; original1068 means 1,068 inputs / 3,204 calls to those same operations. Their original reference and native comparisons must still be completed on the exact current endpoint. Logical-not975 is a different population. Full SOURCE, original32, original3043 and the full dtype/PyTorch contracts retain their existing status.
