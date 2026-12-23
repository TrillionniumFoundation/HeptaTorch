# HIA F64 external gradients with their own view graph

This increment updates one existing HIA function in the qualified savedmul source. It retains all 3,963 functions and 42 units, preserves ownership and function ABIs, and keeps every compiler limit unchanged. The image has 32,702 actual ELF external calls, leaving 66 entries in the fixed relocation capacity.

## Behavior and evidence

A public external F64 gradient may be a tracked nonleaf as_strided view. It may already have a retained gradient, and its parent's public handle may already have been released. Backward uses the seed's logical values while preserving the seed's own graph and existing gradient bindings. The seed can subsequently run its own backward. Complete descriptor validation, public ownership, dtype, rank, scratch, Version, target-shape and logical finite-value checks remain mandatory.

Six cases at ranks 5 and 64 were frozen and run on actual PyTorch 2.15.0+cpu, build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. All passed. The prior savedmul image rejected all six; its failures are included. The updated native image passes all six with exact binary64 bytes, gradient object identity, preservation of held retained aliases and the subsequent seed graph backward. All six cleanup audits and complete wire replays pass.

The same image also passes original16, unchanged selfmul16, arbitrary-axis seeds10, tracked-leaf seeds6, focused192, and original2130 numerical cases plus protocol14. The original16 population now requires all sixteen cases to pass. The combined independent population is 54 cases, each with lifetime and full native wire replay. The fixed original numerical expectations and paired 13-module frontend are unchanged.

The new Torch run rechecked both pinned imported Torch modules' full bytes and nine physical identity fields before and after execution. It did not revalidate every file in the installation. Public native reproduction consumes the frozen actual observations and does not import Torch. Full PyTorch compatibility, the remaining subsystem gates and default-runtime promotion are separate requirements.

## Reproduction

First reconstruct the exact savedmul candidate using the preceding `f64_selfmul_joint_r40_v1` package's pinned restore entry. Pass that complete source directory (including its paired client) as `--basis-source`. Every one of its 60 files is checked against this package's `parent_source_outputs`; the expected parent runtime is `1b03c15e0e4ca6b2fbc1ee0da9ebab9ce3d10e590e59da8335295b67cd90657a`.

Use the compiler, linker and input digest recorded in `INPUTS.json` and `QUALIFICATION.json`:

```sh
python3 -I -S -B tools/current_runtime/f64_tracked_view_seed_r40_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --basis-source /absolute/path/to/restored-savedmul-source \
  --output /absolute/path/to/new-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 INPUTS_SHA256
```

The entry reconstructs the original regression basis, applies the single whole-function update with an exact full-source inverse, rebuilds 42 modules and links once, checks every object and final image, and runs all listed populations. An optional `--evidence` may name an existing restored joint-v6 evidence directory; every required original member remains byte-pinned. Inputs are unchanged throughout execution.
