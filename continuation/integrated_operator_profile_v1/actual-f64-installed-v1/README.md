# Integrated profile: preserved F64 native and installed workflows

This package connects the original F64 backward and installed Python workloads to `operator-inputs-gc-f64-leaf-heaviside-power-v1`. Both original cold-image runs use the same complete integrated source and fourteen-file client. Each actual GitHub job builds and reads its own profile; physical receipts are never copied from another job.

## Entry points

- Native controller: `../actual-f64-v1/run_workflow.py`, with `--mode run|emit --repository ROOT --input ROOT/continuation/integrated_operator_profile_v1/actual-f64-v1/workflow-input.json --input-sha256 bc8c6c2d4051ad7f3cdd7d5945d49b2e567e8e4e20a4d422617e5600aad4e1a7 --scope ACTUAL_SCOPE`.
- Installation controller: `install_workflow.py`, with `--mode run|read|emit --repository ROOT --input ROOT/continuation/integrated_operator_profile_v1/actual-f64-installed-v1/workflow-input.json --input-sha256 f8f7ef328249c134a43fc9c6ce8f2dca950bd4cfd0d119e2f36851e5c41801db --scope ACTUAL_SCOPE`.
- Both require actual CPython 3.12 with `-I -S -B`. Parent execution requires the real `f64-leaf-version` GitHub job context, current checkout `.f64-leaf-version-current`, retained checkout `.f64-leaf-version-retained`, and `RUNNER_TEMP/heptatorch-f64-leaf-version-RUN_ID-RUN_ATTEMPT`. The final installation read child uses the original BASE3 environment.
- `job.yml` is the complete job block for `.github/workflows/hia-integrated-operator-profile.yml`; it is not an independently activated workflow.

## Preserved workload and evidence

The nine original native phases keep their exact deadlines: 600, 600, 600, 4200, 600, 2040, 2040, 600 and 600 seconds. Each independently built image must pass all 28 after cases, all 46 backward attempts and the original two before-mode None refusals. The original complete comparisons, stopped process and stream readers, Owner cleanup, private reference preparation and original reference programs remain required. Actual values are retained before their original comparison. A cleanly stopped native failure is preserved before the second image is attempted; uncertain stops and changed admission evidence still abort.

The four installation phases keep 600, 300, 600 and 600 seconds. The shared `heptatorch_integrated` installer consumes the same completed profile, applies the same 21 loader SOURCE controls and executes the same three native examples. It performs no additional build. Full native, reference, profile and installation readbacks remain required before and after use. Source31a semantics and the original d0f2 reference-wheel build remain distinct; this workflow does not claim source/build equivalence.

## Complete dependencies and budget

The native input declares 178 files, 95 Python files and 26,964,880 bytes. The combined input declares 184 files, 99 Python files and 27,200,628 bytes. The complete current checkout has 186 paths, including the combined workflow and its input; all 68 retained paths stay pinned to the original detached commit. Both preflight programs are included whole in `job.yml` and compile every fixed Python input before project entry.

Native execution keeps its original 13,080-second outer envelope and 220-minute step; installation keeps 2,400 seconds and 42 minutes. All nine workflow steps total 303 minutes inside the original 320-minute job budget. The original 270-minute native-only envelope remains metadata for the unchanged native subtask. The combined job is governed by 320 minutes. The original 278 emission roles remain the prefix of all 340 combined roles; one shared 2 MiB console limit and complete artifact retention are unchanged.

## Reproducible source review

`complete-workflow-derivation.json` contains complete forward and inverse routes for four programs, nineteen literal groups, two JSON inputs and twenty-four whole fields. Only explicit profile, package and schema selection changes in the Python programs. All other program bytes remain original. It also contains seven complete job-block replacements and the unchanged retained-checkout and scope blocks.

`review-entry.js` accepts a complete pinned UTF-8 reader and a full identity function. Its complete result is `complete-hosted-review.json`: 1,275 checks over 190 whole files and 28,286,241 bytes. This is hosted JavaScript source and interface review. Actual CPython, HIA, Torch, installation and numerical qualification remain pending real execution. The full PyTorch acceptance state is unchanged.
