# Public F32 RReLU candidate

This connects `nn.functional.rrelu` and `nn.RReLU` to native HIA opcode 65560. Tensor arithmetic, random draws, saved noise and gradient accumulation run in HIA. Python transports arguments and exposes the public objects.

The finite scope is out-of-place F32, ranks zero through four: training/evaluation, equal and negative bounds, scalar/empty/rank-four tensors, transposed and gapped inputs, a 17-element tail, `no_grad`, non-differentiable inputs and module modes. The frozen plan contains 18 cases and 52 observation stages. Other dtypes, higher ranks and in-place execution remain open.

## Actual baseline

Reference 91962 passed all 18 cases and 52 stages on the explicitly pinned PyTorch `2.15.0+cpu`, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one intra-op/inter-op thread. Child CPU was 22.464114 seconds; outer wall time was 27.226383 seconds. This build has its own identity, separate from the full upstream acceptance contract.

Native 78187 used the unchanged e157 image `186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6`. It completed 18 cases, 52 stages, 1,783 frames and 52 successful public object audits. All observed output bits, gradient bits and complete 5,056-byte RNG states matched. Its original overall result remains **FAIL**: 2 complete passing cases, 16 missing public gradient-node classifications, and two additional module `repr` differences. All 32 original metadata-query refusals are retained.

Native child CPU was 5.605738 seconds and outer wall time 5.854840 seconds. The comparison exited one; both EOFs and cleanup completed. Each original cohort retained 90-second CPU, 120-second worker, 150-second outer, 2 GiB address-space and nice 19 bounds. These are finite application observations, without aggregate cgroup or complete PyTorch qualification.

## Candidate revisions

`candidate-v1` is the exact executed client. `candidate-v2` adds `RreluWithNoiseBackward0` as public tag 52 and fixes `Module.__repr__` line selection. Its complete inverse and successful source-only preparation are included. New native qualification requires the corresponding HIA classification and single-parent edge admission. The numerical kernel and RNG implementation remain unchanged.

The default release remains `currente157_public_optimizers_release_v1` pending the combined candidate's own native and API checks.

## Complete originals

`baseline-delivery-v1/CAPTURE_REPORT.json` binds the base64 carrier and full member manifest. It contains all 200 original files: case observations, complete reports, every native request/response byte, transport and process records, source controls, and reference source/license files. Original JSON is never reserialized.

`RESTORE_BASELINE.py` independently checks and restores every member. The actual result is in `baseline-restored-v1/RESTORE_REPORT.json`. Source-only preparation, capture and restore requests, logs and terminal records are included separately. Restoring these records does not replay either cohort. `COMPLETE_DELIVERY.json` records the published Git blob identities.
