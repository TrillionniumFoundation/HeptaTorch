# HIA F64 seed, parent release, and gradient reset increment

This package reconstructs the qualified 3,951-function, 42-unit native HIA image from the published joint-v6 source. It changes six complete functions, adds one public external-seed validator, and relocates eight unchanged complete functions between units. All 14 compiler limits remain unchanged. The actual ELF has 32,768 external calls.

## Behavior

F64 rank-5 and rank-64 external seeds now use their actual strides, including three and five active axes and overlapping seed views. Unused NaN storage gaps are ignored; a logical nonfinite seed is rejected before changing gradients, and a subsequent valid backward remains usable. Releasing a retained parent public handle and assigning `grad = None` preserve the internal retained graph and existing public gradient aliases.

The original independent 16-case suite has 14 passes and two preserved failures: rank-5 and rank-64 `view * view` forward support is still missing, so those saved-value version cases do not reach their version check. All 16 lifetime audits and complete native wire replays pass. The ten additional seed controls pass. The unchanged 192 focused cases and original 2,130 numerical cases plus 14 protocol controls pass on the same image. These results are an incremental qualification; the full PyTorch rewrite and all 17 subsystem gates remain open.

## Reproduction

Run unoptimized Python with `-I -S -B` and the exact native compiler and linker identified in `INPUTS.json`. Use the complete repository containing the pinned joint-v6 package and its published dependencies. Take the exact input digest from `QUALIFICATION.json`.

```sh
python3 -I -S -B tools/current_runtime/f64_seed_release_joint_r40_v7/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/new-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 INPUTS_SHA256
```

The entry restores source, recompiles all 42 modules, links once, checks all exact object and image bytes, executes the complete original16 and new10 populations, and runs original192 plus original2130/14. The original16 failure report is retained in full; the enclosing qualification explicitly requires those two known failures and does not relabel them as passed. An optional `--evidence` can point to a previously restored original evidence directory; its required manifests and members are still checked by their fixed byte pins.

The original numeric oracle, fixtures, comparison logic, and paired 13-module frontend are preserved. The larger seed population has an explicit derivation and independent exact dyadic expectations. No fresh Torch execution is claimed by this package. The two historical saved-value failures and remaining full-system gates are recorded separately in the qualification.
