# Binary64 Adam beta complements

This HIA component computes `1 - beta` at binary64 precision before an optional binary32 conversion. Its two new entry functions accept the original unsigned 64-bit representation of a Python scalar beta. Values in `[0, 1)`, including either signed zero, are accepted. Negative nonzero values, NaNs, infinities and values at or above one return the explicit `ffffffffffffffff` sentinel. The F32 result occupies the low 32 bits of a u64; a valid result cannot collide with that sentinel.

The complete ten-function module contains the two already published scalar64 option validators and six exact software IEEE helpers from the actual common3700 parent. The [basis](basis.json) binds every complete helper to that parent; no helper arithmetic body is edited. `adam_scalar64_beta_complement64` calls the original binary64 subtraction after constructor validation. `adam_scalar64_beta_complement32` narrows that result once.

The [fixed oracle](../../../tests/adam_scalar64_beta_complement_v1/oracle.json) contains 145 distinct beta words and 290 calls. It includes all 53 representable `1 - 2**-k` centers, selected adjacent rounding boundaries, signed zeros, subnormals, nonbinary decimal betas, NaN payloads and seeded bit patterns. Expected values are frozen from CPython binary64 subtraction and `struct.pack` binary32 conversion without importing HIA or Torch.

All 290 cases pass the bounded independent scalar source-semantics checker. The complete [report](../../../tests/adam_scalar64_beta_complement_v1/evidence/source-semantics-and-H-service-v1/root-scalar-model-report.json) retains every input, expected word, observed word, call count and instruction count. All 290 cases also pass actual native execution through the exact ABI3 compiler and HIA entropy-session linker. Two independent compilations and links produce byte-identical objects and a 24,576-byte image (`f26b95ece43ff8416c29b6f30f98bd2a39e4b65dd272cc0ca580eec984623475`). The root independently recovered all 106 success/failure records, verified every complete archive member and recomputed all expected binary64/binary32 words before comparing all 145 native response frames. Installed-service HIA Core admission remains pending.

## Actual execution state

Native job `1a28cdfd358-774e-781b` is authoritatively succeeded with exit 0, complete durable output and empty stderr. The full [native report](../../../tests/adam_scalar64_beta_complement_v1/evidence/native-abi3-v1/native-report.json) and [independent root review](../../../tests/adam_scalar64_beta_complement_v1/evidence/native-abi3-v1/root-complete-review.json) retain every expected/observed word and the complete process outcomes.

The actual entropy-session entry is `step(readbuf, mutbuf, buffer, readbuf) -> (buffer, u32)`; the fourth argument is the borrowed entropy buffer. The wrapper accepts it without consuming randomness. The exact production linker and all original source/object/module/stack gates are unchanged. The prior three-argument wrapper compiled but was correctly rejected by that linker. That complete failure, the earlier source-pin typo and shallow source-directory failure remain in the v1/v2/v3 archives alongside the complete 50-record v4 success archive. Only the two wrapper signatures changed between the link failure and success; the numeric HIA module and all frozen expected values stayed identical.

Original source-retention job `772a` has now been recovered as completed, retaining the exact 16,397-byte source. The original installed-service context `771d` and auxiliary compiler-copy observation `7782` remain unresolved; independent ABI3 execution does not resolve those service histories. `check_native.py` continues to target the installed backend's scalar ABI, while the new `abi3/qualify_abi3.py` uses the actual private descriptor ABI and the production HIA session linker.

## Reproduce the native component

The closed [ABI3 input package](../../../tests/adam_scalar64_beta_complement_v1/abi3/) contains the exact sources and original checker dependencies used by the successful native job:

```sh
python3 -I -S -B tests/adam_scalar64_beta_complement_v1/abi3/qualify_abi3.py \
  --toolchain /path/to/exact/toolchain \
  --workload tests/adam_scalar64_beta_complement_v1/abi3/workload.json \
  --output /new/native-beta-output
```

The tool directory must contain the exact `stack-module-compiler` and `stack-linker-session` pinned by the qualifier. It checks both tools and every input, uses the original 120-second per-tool limit, checks decoded frames and the complete 8 MiB stack budget, requires both build generations to match, and executes the complete frozen workload once. No expected word is regenerated from HIA output.

## Reproduce source semantics

Run `prepare_oracle.py --output /new/oracle` to produce the complete frozen workload. Then run `check_scalar_model.py --source complement.hepta --workload /new/oracle/workload-compact.json --output /new/report.json`, with Python `-I -S -B`. The model parses the whole module, bounds each call and instruction count, uses exact unsigned arithmetic, and has no memory operations or host code evaluation.

Optimizer option transport, the complete bias-correction exponent path, integration with real parameter tensors and same-image optimizer regression remain open. This component does not change any existing optimizer wire format or full-goal acceptance count.
