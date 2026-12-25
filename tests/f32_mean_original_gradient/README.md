# Original CPU F32 mean variant and gradient test

This package prepares one unchanged upstream test method for a completed HeptaTorch image. The Torch and native test have not been executed as part of this publication. Packaging, source parsing, and rejection of unbound requests do not establish numerical, gradient, Owner, or graph qualification.

## Fixed scope

The selected method is `TestCommon.test_variant_consistency_eager` from PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Its original CPU `torch.float32` selection and reduction sample generator yield 20 specifications across shapes `[]`, `[2]`, `[3, 5]`, and `[3, 2, 1, 2]`. These are static specifications; this package does not contain generated test tensors or observed passing scores.

The five implementation files (`common.py`, `selection.py`, `reference.py`, `native.py`, and `run.py`), both Owner files, the selected method, sample generators, and comparator are preserved byte for byte from the reviewed preparation. Only the original method-selection decorator is removed when selecting the method; the original body, nested loops, class metadata, setup, teardown, and assertions remain. The original seed is 1234. No tolerance, expected value, dtype, or sample is substituted.

A complete run must observe 60 mean calls, 40 backward calls, and 40 original assertions. This includes the second expected-forward traversal in the original inplace-storage helper: the original unfiltered `inplace_ops` list has two entries even though the filtered mean inplace-variant tuple is empty. The original comparer also makes 180 cross-backend value comparisons: 60 forward results, 40 backward-seed sums, and both operands of the 40 original assertions. These counts are required checks, not observed outcomes.

The method compares forward values and input gradients. It does not test `MeanBackward` identity, `next_functions`, Saved-field identity, empty-tensor behavior, or the separate excluded double/complex-double gradcheck. Those obligations remain open. The excluded `original/test_ops_gradients.py` is included unchanged for provenance and is never selected or executed here.

## Repository dependencies

Install this directory as `tests/f32_mean_original_gradient` in the main repository. The unchanged implementations use `ROOT = SUITE.parents[1]`. `FIXED_INPUTS.json` pins the three existing compatibility files and three existing test-framework files; the binder checks all six complete files. They are dependencies already present in the repository and are not duplicated into this package.

`PACKAGE_FILES.json` lists every other package member with complete byte count and SHA-256; it excludes itself. It includes this README, the binder, both licenses, and the public metadata-projection receipt. Neither this package nor its manifest contains a bound request, native image, reference interpreter, or private execution path.

## Bind completed inputs

`bind_request.py` accepts only real completed inputs and writes a new request outside the repository. It does not execute a test, compile, build, or start a process. Supply actual source and successful cold reports, the actual matching fourteen-client root, and the original reference interpreter.

```sh
python3 -B tests/f32_mean_original_gradient/bind_request.py \
  --source "$SOURCE_PROOF" \
  --cold "$COLD_REPORT" \
  --client-root "$CLIENT_ROOT" \
  --reference-python "$REFERENCE_PYTHON" \
  --output "$REQUEST_OUTSIDE_REPO"
```

The binder requires the cold report's complete `source` identity to match the supplied source report exactly, obtains the native image only from that cold report, and calls the unchanged `common.check_inputs`. That function checks the complete package and framework, the original fourteen limits, all 82 source files, all fourteen clients, the successful 64-unit/65-process cold result, the bound ELF, and the reference executable. The binder also requires the reference executable's original content identity: 32,185,208 bytes and SHA-256 `56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574`. A matching interpreter alone is insufficient; the original strict reference-custody checks remain in the actual test runner.

The binder rejects missing inputs before reading input files. It rejects an existing request destination, symlinked binding paths, and an output location inside the repository. A successful binder result is named `BOUND_INPUTS_ONLY_NOT_EXECUTED`; it is not a test result.

## Future test execution

After separately binding and authorizing an actual completed image, run from the repository root:

```sh
python3 -B tests/f32_mean_original_gradient/run.py \
  --request "$REQUEST_OUTSIDE_REPO" \
  --output "$RUN_OUTSIDE_REPO"
```

The unchanged runner executes strict reference capture, native execution with complete Owner/frame replay, and strict original comparison. Both reference stages retain the pinned PyTorch installation, dependencies, original `TestCase.assertEqual`, and custody checks. Native execution retains real mean, sum, backward, gradient clearing, all eight Owner tables, and complete wire-byte replay. A failed child, failed assertion, failed custody check, incomplete Owner state, or replay mismatch cannot count as a pass.

The existing child budgets remain 300 seconds for each reference phase, 300 seconds for native execution, and 10 seconds per native exchange. The original 600-second preparation budget is not a test-run budget. A future outer supervisor must be explicitly bound for the complete three-stage execution and readback; this publication creates no such job, schedule, or timeout override.

## Metadata projection and licenses

`PUBLIC_METADATA_PROJECTION.json` records the two mapping-path substitutions and the dependent `FIXED_INPUTS.json.gradient_mapping` update. Both upstream source paths are package-relative, and the mapping content pin is recomputed. All other original metadata values remain unchanged. Complete original private JSON text and exact forward/inverse records are retained privately; they are not included in this public package.

PyTorch's fixed license is `LICENSE.pytorch`, copied unchanged from the same upstream commit. The original expecttest 0.3.0 source and `dependencies/expecttest-0.3.0/LICENSE` remain unchanged. See `DEPENDENCY_PROVENANCE.json` for its original source identity.
