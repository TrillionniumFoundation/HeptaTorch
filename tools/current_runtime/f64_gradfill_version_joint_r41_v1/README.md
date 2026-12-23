# Owned gradient reset, no-grad fill and leaf contribution version increment

This scope applies three complete existing HIA function replacements: gradient_assign, native_f32_nograd_fill_admit_v1 and r41_selfmul_backward. It adds one unchanged whole function owner move: scalar_previous_command_argument moves from scan3920v1_21 index 106 to scan3920v1_22 index 104 (zero based). All previous 934 whole function owner moves and all thirteen client modules remain unchanged.

The exact parent is f64_seed_axes_joint_r41_v1 at e77c498a006ab2328765e9baf86aba1ac6e07385. Its complete published INPUTS.json is bound without edits. The full source has 3,966 functions in 42 units and 32,305 actual external calls, leaving 463 slots. All fourteen compiler and linker limits stay unchanged. Exactly five source files differ: the aggregate runtime, manifest and three unit files.

## Portable source transform

The original eighteen-file component is copied without edits. It validates complete source membership, whole functions, the full 934-move plan, the sole additional move, complete declarations and all sixty output byte pins. The report path must be outside the fresh output directory.

    python3 -I -S -B component/apply.py --basis /absolute/seed60 --output /absolute/gradfill60 --report /absolute/forward.json --inputs-sha256 4c0aceb96d7e7611ffded522ecffe9b68351ead80d421ae0686658f1409280c6
    python3 -I -S -B component/apply.py --basis /absolute/gradfill60 --output /absolute/restored60 --report /absolute/reverse.json --inputs-sha256 4c0aceb96d7e7611ffded522ecffe9b68351ead80d421ae0686658f1409280c6 --reverse

## Public reproduction

The public runner accepts exactly sixty source files or the published seed transform output with its original apply-report.json. For the latter it verifies the complete original report, all sixty output pins and all nine physical fields before copying the unchanged source files into a fresh component input. It does not alter the parent source or the original portable component.

    python3 -I -S -B run.py --repository /absolute/repository --basis-source /absolute/published-seed-source --output /absolute/fresh-run --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session --inputs-sha256 INPUTS_SHA256

The entry restores every archived prior record, executes the complete source forward and reverse, runs the unchanged cold controller with forty-two actual compiles and one link, and checks every object and the final image. It then runs the original owned16, protocol16, highaxis14 and frozen parent108 controls. Those 154 cases retain their original numerical comparisons, lifetime checks and complete wire replay. Both new probes retain all 84 descriptor words and all eight owner tables. Their source, scenarios and references are unmodified.

## Reference domain and retained failures

The owned reference has a documented input-domain correction. The original Torch reshape constructor created an implicit hidden base, while the native constructor created an owned non-view root. Exactly one detach was added to the Torch constructor; the complete capture inverse and original scenario code are preserved. The actual capture and independent native analysis observed 48 owned creations. The old sixteen failures and both hidden-base diagnostics remain in the archive. No passing result or equivalence is claimed for the old hidden-base input.

The complete same-image 192 + 2130 + 14 regression is included as a separate previously executed record. This public wrapper does not rerun that regression or the previous Torch capture. Its report identifies the fresh 154 cases and 43 native build processes separately.

## Complete prior records

lineage/ARCHIVE.json binds every archive part and original member. It retains the source producer and proof, all sixteen qualification reports, the constructor/domain proof and all six history classes, including the 257-function rejection, initial sixteen failures and metadata packaging failure.

    python3 -I -S -B restore_records.py --archive /absolute/package/lineage/ARCHIVE.json --archive-sha256 ARCHIVE_SHA256 --output /absolute/fresh-history

The public runner executes this restoration and validates every original byte. Original session trace directories remain at the recorded host paths; the archive manifest states its exact member set.

The client is the fixed a971bbcb tensor-client family. External client acknowledgments and additional no-grad features are outside this increment. Original35, all17 gates, default promotion and a complete PyTorch rewrite are not claimed here.
