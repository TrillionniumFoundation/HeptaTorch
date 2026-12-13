# Selected Half/F64 detach entries: complete native result

The two original jobs succeeded for the selected entries and independent dense detach lifecycles. The original Half47 and F6448 full-suite results remain FAIL. The other 46 and 47 children were not rerun. The default runtime is unchanged.

| Family | Original requests | Success | Retained refusal | Independent detach lifecycles | Native children | Exact checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Half | 239 | 96 | 143 | 2 | 1 | 11539 |
| F64 | 87 | 28 | 59 | 1 | 1 | 3468 |

Each independent lifecycle checks a distinct Tensor sharing Storage and Version, both mutation directions, source release, a stale source refusal and final output release. The full original reports record zero final live public nodes.

The complete original reports contain 33,873,999 bytes. Their exact physical zlib bytes are preserved as canonical base64 in half-report.json.zlib.b64 and f64-report.json.zlib.b64. Decode base64 and then zlib to obtain the original JSON, without parsing and reserializing its 64-bit metadata. The original size and SHA256 of each report and every transport part are in transport-index.json. All 26 original transport SDK capsules are present under original-read-SDK/. The root independently checked all 101 parts, decoded both complete reports, and checked all 15,007 actual/expected comparisons.

root-complete-result.json records the complete verification and limits. root-validation-report.json contains independent restoration and semantic checks. root-verifier.py is the actual local verifier used against the frozen input paths; it records its original path layout rather than claiming to be a portable runner.

This result qualifies the selected measured scope on the recorded executable. It does not close the full dtype gates or full PyTorch acceptance. The original F64 cold-admission field actual_original_build_inputs_rechecked is false and remains false. No build was executed during report readback.

predecessor-source-failure-root-closure.json preserves the complete failed SOURCE13e6c report, including the correction for two derived JavaScript nanosecond fields. The original failure and original raw index remain unchanged.
