# Exact floating step reference for the HIA Adam step64 path

The reference decodes each binary32 or binary64 word as an exact signed dyadic, adds the integer one with BigInt arithmetic, and rounds once to nearest with ties to even. Binary32 results are then widened exactly to binary64. The integer predicate uses exact dyadic divisibility, independently of the HIA exponent validator's bit-mask implementation.

The source review checks 60 manually specified bit-word fixtures, 19 direct validator cases, 16 general dyadic rounding cases, every exponent field with 14 signed fraction representatives, and 4,096 deterministic sampled words per format. The complete run performs 169,538 checks. Host DataView arithmetic provides a second finite arithmetic comparison; it is not a PyTorch or HIA native execution.

The step helper validates the updated word. In particular, an original negative zero becomes positive one; original minus one becomes positive zero, which the helper rejects even though the exponent validator accepts positive zero. At binary32 2^24 and binary64 2^53, adding one can leave the representable value unchanged. An odd tie rounds to the next even significand. These cases must be retained in native boundary applications.

The independent model does not decide the outer entry's admission of the original tensor state, write stored optimizer state, or evaluate the power and parameter-update result. It classifies NaNs without fixing their payload. Native application qualification must execute the actual HIA body and compare the complete original public observations separately.

Use buildStepWordOracle from ieee_step_oracle.js and runStepWordOracleChecks from review.js. Both modules have optional CommonJS exports and no external dependencies. The ready receipt includes a whole-blob replay loader and immutable bindings to the three complete HIA helper bodies.
