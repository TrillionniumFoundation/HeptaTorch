# Exact binary64 Adam option validation

`options.hepta` supplies two pure HIA functions for the numeric scalar domain of a future lossless Adam-family option entry. Arguments carry the complete unsigned64 IEEE754 binary64 payload. Valid beta values just below one remain valid even when an early binary32 conversion would round them to one.

`adam_scalar64_option_valid(field, word)` accepts fields0 through4 for learning rate, beta1, beta2, epsilon and weight decay. The beta interval is `[0,1)`; the other three scalars require nonnegative values. Negative zero is accepted, NaNs are rejected, and positive infinity follows the pinned numeric constructor checks. `adam_scalar64_defaults_valid` checks all five words, two canonical0/1 flags, and a zero reserved word.

The constructor reference is [PyTorch Adam at the pinned commit](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/adam.py). Tensor-valued options and full optimizer update semantics have separate contracts.

## Actual validation

The installed HIA whole-program verifier admitted the complete two-function Core. HIA direct code generation emitted the retained3080-byte object, without LLVM or an external assembler. The original shared image also passed complete same-implementation encoding reconstruction. The independent native-refinement profile does not cover this two-function, eight-argument program, so no such proof is claimed.

The independent oracle contains280 option cases and146 complete defaults cases: signed zero, subnormals, nextafter boundaries around one, negative values, infinities, NaN payloads, nonbinary beta values, invalid selectors, flags and the reserved word. A separate root process executed all426 cases on the retained original object linked with GNU ld2.44, with zero mismatches. Every complete result and exact argument word is preserved in the test evidence. The root ELF differs from the original GNU ld2.42 ELF; both identities are kept separately.

The original H evaluation reports a complete unchanged result for its frozen426-case workload. Its baseline and candidate are the same artifact. The original measurement/image read operations remain UNKNOWN and are retained under their original job identities; the root result is independently obtained and does not relabel those reads. The full cost ledger remains retained by the HIA service. No optimization benefit or global runtime adoption is claimed.

## Reproduce the complete oracle and native workload

From the repository root:

```sh
python3 -I -S -B tests/adam_scalar64_options_v1/prepare_oracle.py --output build/adam-scalar64-oracle
python3 -I -S -B tests/adam_scalar64_options_v1/check_native.py --image /absolute/path/to/built.so --image-sha256 YOUR_WHOLE_ELF_SHA256 --workload build/adam-scalar64-oracle/workload-compact.json --output build/adam-scalar64-native-result.json
```

Both output locations must be fresh. The workload is frozen at426 cases and exact SHA256. The native harness calls the compiled exports and compares their return values with the independent expected values; it does not compute replacement expected results.

## Integration work

This component does not change the existing runtime's F32 option carrier. Ordinary optimizer transport, binary64 coefficients and bias correction, nonbinary-beta update order, and actual F64 parameter/moment updates remain to be integrated and qualified. Original14, original35 and full-PyTorch acceptance remain open.
