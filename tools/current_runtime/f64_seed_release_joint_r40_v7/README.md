# HIA F64 seed, parent release, and gradient reset increment

This package reconstructs the qualified 3,951-function, 42-unit native HIA image from the published joint-v6 source. It changes six complete functions, adds one public external-seed validator, and relocates eight unchanged complete functions between units. All 14 compiler limits remain unchanged. The actual ELF has 32,768 external calls.

## Behavior

F64 rank-5 and rank-64 external seeds use their actual strides, including three and five active axes and overlapping seed views. Unused NaN storage gaps are ignored; a logical nonfinite seed is rejected before changing gradients, and a subsequent valid backward remains usable. Releasing a retained parent public handle and assigning `grad = None` preserve the retained graph and existing public gradient aliases.

A leaf external gradient may also have `requires_grad=True`, with or without its own existing gradient. Backward uses its logical values, preserves the seed and its own gradient object, and publishes detached target gradients. The complete rank-n descriptor validation remains mandatory. The source extension admits the Boolean requires-grad field at byte 32 while retaining zero requirements for descriptor fields 24, 40, 48 and 56, plus the existing dtype, shape, public ownership, scratch and Version checks.

## Qualification

The six tracked-seed cases were run first on actual PyTorch 2.15.0+cpu, build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. All six passed. The prior HIA image passed two and failed four; its complete failure report is retained. The updated HIA image passes all six against the complete frozen Torch observations, including exact binary64 gradient bytes, shapes, leaf gradient identity, replacement of retained gradients, seed state and existing seed-gradient identity. Every case also passes explicit lifetime cleanup and complete native wire replay.

The original independent 16-case suite retains 14 passes and two failures: rank-5 and rank-64 `view * view` forward support is still missing in this image, so those saved-value version cases do not reach their version check. All 16 lifetime audits and wire replays pass. The ten arbitrary-axis seed controls, unchanged 192 focused cases, and original 2,130 numerical cases plus 14 protocol controls pass on the same image. Full PyTorch compatibility and the 17 subsystem gates remain open.

The fresh Torch reference run checked the complete bytes and nine physical identity fields of its two pinned imported Torch modules before and after execution. It did not revalidate every file in the Torch installation. The exact reference generator, invocation request, six-case plan, observations and process receipt are included. Public native reproduction compares against those frozen observations and does not import Torch.

## Reproduction

Run unoptimized Python with `-I -S -B` and the exact native compiler and linker identified in `INPUTS.json`. Use the complete repository containing the pinned joint-v6 package and its published dependencies. Take the input digest from `QUALIFICATION.json`.

```sh
python3 -I -S -B tools/current_runtime/f64_seed_release_joint_r40_v7/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/new-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 INPUTS_SHA256
```

The entry reconstructs all 60 source and frontend files, recompiles all 42 modules, links once, checks exact object and image bytes, and executes original16, arbitrary-axis10, tracked-leaf6, original192 and original2130/14. The enclosing qualification preserves the original16 failure report and explicitly requires its two known failures. An optional `--evidence` may point to a previously restored original evidence directory; required manifests and members remain byte-pinned.

The numerical oracle, fixtures, comparison logic and paired 13-module frontend are unchanged. Source and observer derivations include exact inverse checks.
