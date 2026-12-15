# Common2019 complete original Sum32 CI

The workflow `.github/workflows/common2019-originalsum32.yml` reconstructs the complete native ancestry, builds both common2019 images, and checks all 117 actual artifacts. Its first 12 build steps are the complete existing fixed build prefix; only the work-directory spelling and workflow routing differ. All 32 original Sum32 cases and all 626 frozen reference events then run through `tests/common2019_originalsum32_v1` on the second image. The complete original qualifier and every native transport receipt are re-read; both entire native images and all ancestors are rebound after execution.

The exact original shared-reference contract requires `Torch_executed = false`. This CI does not install or rerun Torch and does not substitute a different reference. Source and static checks do not confer runtime qualification.

All actual and failed streams, fixed original source archives, full raw observations and native build ancestry are archived. Artifact upload requires a finalized artifact ID and SHA-256 digest. Full PyTorch compatibility remains incomplete.
