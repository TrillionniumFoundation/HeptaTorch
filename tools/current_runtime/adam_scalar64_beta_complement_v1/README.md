# Binary64 Adam beta complements

This HIA component computes `1 - beta` at binary64 precision before an optional binary32 conversion. Its two new entry functions accept the original unsigned 64-bit representation of a Python scalar beta. Values in `[0, 1)`, including either signed zero, are accepted. Negative nonzero values, NaNs, infinities and values at or above one return the explicit `ffffffffffffffff` sentinel. The F32 result occupies the low 32 bits of a u64; a valid result cannot collide with that sentinel.

The complete ten-function module contains the two already published scalar64 option validators and six exact software IEEE helpers from the actual common3700 parent. The [basis](basis.json) binds every complete helper to that parent; no helper arithmetic body is edited. `adam_scalar64_beta_complement64` calls the original binary64 subtraction after constructor validation. `adam_scalar64_beta_complement32` narrows that result once.

The [fixed oracle](../../../tests/adam_scalar64_beta_complement_v1/oracle.json) contains 145 distinct beta words and 290 calls. It includes all 53 representable `1 - 2**-k` centers, selected adjacent rounding boundaries, signed zeros, subnormals, nonbinary decimal betas, NaN payloads and seeded bit patterns. Expected values are frozen from CPython binary64 subtraction and `struct.pack` binary32 conversion without importing HIA or Torch.

All 290 cases pass the bounded independent scalar source-semantics checker. The complete [report](../../../tests/adam_scalar64_beta_complement_v1/evidence/source-semantics-and-H-service-v1/root-scalar-model-report.json) retains every input, expected word, observed word, call count and instruction count. Native execution and HIA Core admission remain pending.

## Actual execution state

The original HIA service context job `771d` and source-v2 retention job `772a` have unresolved observations after SSH deadlines. Their complete original requests, accepted identities and observation errors remain in the evidence directory. No replacement context, candidate or evaluation was allocated. The earlier workload-retention job `76fb` was resolved to its original completed result before creating the context.

A separate read-only copy of the already pinned ABI3 compiler is original job `7782`, currently launch-unknown. It is not a replacement for either HIA service job and has not executed a compiler. The installed HIA native backend and the older ABI3 descriptor compiler have different function calling conventions; the supplied `check_native.py` targets the installed backend's scalar ABI only. ABI3 objects require their published argument/result-slot convention.

## Reproduce source semantics

Run `prepare_oracle.py --output /new/oracle` to produce the complete frozen workload. Then run `check_scalar_model.py --source complement.hepta --workload /new/oracle/workload-compact.json --output /new/report.json`, with Python `-I -S -B`. The model parses the whole module, bounds each call and instruction count, uses exact unsigned arithmetic, and has no memory operations or host code evaluation.

Optimizer option transport, the complete bias-correction exponent path, integration with real parameter tensors and same-image optimizer regression remain open. This component does not change any existing optimizer wire format or full-goal acceptance count.
