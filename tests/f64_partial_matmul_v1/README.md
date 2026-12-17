# F64 matmul command 58 contract tests

All tests use the actual frozen 2859 HIA executable. `native.py` imports the original 44-case population and compares command 58 with the existing fixed actual PyTorch observations. `reference.py` creates an additional 20-case fixed PyTorch observation using all 11 original provenance checks; `errors.py` checks those observations, including retained gradients, independent ready leaves, shared paths, Saved release and retry errors. The comparisons are exact for logical/storage bytes, layout, Version and gradient identity.

`atomic.py` preserves all original command 57 test functions. Its only changes are the case path and exact source, native and function-count identities, recorded by `atomic-identity-changes.json`. Its eight intentional atomic error-side-effect differences from PyTorch stay visible. `controls.py` checks invalid retain flags, wrong seed shape, whole-packet rollback, saved-Version atomic rejection, command 58 committed prefixes and stopped suffixes, and the existing F32 fallback.

Observed results: 44 partial cases, 20 additional error cases, 44 atomic ABI cases and 6 controls all passed their declared contracts: 114 cases, 10,239 frames, 20,478 complete Owner endpoints. Actual PyTorch state comparisons cover the first 64 cases. A separate eight-error diagnostic is a subset and is not added to the total.

Example standalone command:

```sh
python3 -I -S -B tests/f64_partial_matmul_v1/native.py \
  --build native2859-v1 \
  --reference reference2850-v2/reference.json \
  --support <repository>/tests/f64_clone_input_matmul54_native_v1 \
  --output <new-output-directory>
```

Use `errors.py` with `--reference reference2859-errors20-v1/reference.json` for the additional error population. Each result directory retains raw transport and complete compressed Owner snapshots. `native2859-partial-errors20-v1` retains the initial failed observer run; no failed data or fixed-reference assertion was erased or weakened.
