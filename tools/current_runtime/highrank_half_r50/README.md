# Strict high-rank FP16 / BF16 leaf integration

This package exposes the existing HIA u1524_rankn_leaf_enable constructor and
connects its strictly validated leaves to the public descriptor path. It
operates on a fresh complete assembly and does not change a frozen package or
the default runtime selection.

## Implemented behavior

The matching and canonical clients admit requires_grad=True for rank 5–64
FP16 and BF16 literals and send native opcode 202/action 1 after ordinary
literal creation. The native constructor checks geometry, Storage, Version,
complete leaf state and ownership. Python does no arithmetic.

apply_native.py adds a fallback to rankn_descriptor_valid only after the
existing descriptor chain rejects a node. The fallback must pass the complete
existing u1524_rankn_leaf_descriptor_valid check and must have rank greater
than four and dtype FP16 or BF16. This connects public metadata, byte read,
finalizer and release operations to the checked native leaves.

The HIA edit changes one function, adds two blocks and twenty instructions,
preserves every function signature and all other 4,454 function bodies, and
uses existing callees in the same compilation unit. All 64 units, 110 assembly
files, original builder limits and SSA declaration checks remain enforced.

## Reproduction

Start from the complete fb1b2ab3 capacity assembly, or a complete validated
assembly that preserves the pinned descriptor function and client preimages:

    python3 -I -S -B tools/current_runtime/highrank_half_r50/apply_native.py \
      --base-assembly /absolute/path/to/capacity/candidate \
      --output /absolute/path/to/fresh/half-leaf-candidate

Cold-build with the candidate's unchanged source82/tools/current_runtime/build.py,
the exact compiler and linker, and the original 600-second / 4-GiB process
envelope. Do not reuse objects or change builder limits. Then run:

    python3 -I -S -B tests/highrank_half_r50/native_leaf_probe.py \
      --client /absolute/path/to/half-leaf-candidate/client14 \
      --native /absolute/path/to/native-build/heptatorch \
      --output /absolute/path/to/fresh/leaf-probe

    python3 -I -S -B tests/frozen_cast_r50.py \
      --basis build/highrank-basis \
      --assembly /absolute/path/to/half-leaf-candidate \
      --build /absolute/path/to/native-build \
      --population highrank196 --client matching \
      --output /absolute/path/to/fresh/highrank196

apply.py supplies the constructor client-only overlay. On the capacity image,
native 202 leaf query/read/release succeed but public opcode 96 and opcode
147 metadata reject the leaf with status 9. The HIA descriptor integration
is needed for public construction.

## Evidence scope and recovery

Before an execution-environment reset, this exact HIA change cold-built to
native SHA-256 63ec7cbaaa3675ba26aaacc366d126628cc99bfb7a875da1c91f39728f27ace0,
16,711,680 bytes. All 64 compiler invocations and the linker succeeded without
object reuse. Eight public native leaf cases passed: FP16/BF16 at ranks 5, 6,
16 and 64, each checking construction, metadata, raw bytes, release, audit and
session close.

The original frozen highrank196 comparison completed with 0/196 strict matches:
144 source constructions succeeded, 52 source-layout constructions still
failed, and cast/backward/gradient-query gaps remain. All post-case audits and
both native process cleanups succeeded.

The original local files were lost in the environment reset. A fresh cold
build after restoration reproduced both the runtime source SHA-256
879b834c4824b2f28ab85f0084b35bd8a8924da5dab31b879310cfc0a50a0d91 and the exact
native image SHA-256 above. All 65 native tool invocations succeeded again in
62.43 seconds with 170,820 KiB child maximum RSS. The full eight-case native
leaf probe passed again. Current retained reports are in
tests/highrank_half_r50/evidence/ with the suffix recovery.json.

The 0/196 cast comparison described above is a historical observed result;
its old local report was lost and is not substituted for fresh evidence.

## Optional stop-gradient extension

The --nondifferentiable-casts option additionally composes three native edits:
checked empty gradient queries for high-rank half leaves, native half-to-integer
conversions that stop gradient recording, and missing-gradient errors for
untracked high-rank outputs with validated seed geometry and dtype category.
The option preserves every existing function signature and all original limits.
Its separate native and frozen-population reports determine its qualification.

Leaf construction and lifetime tests do not qualify high-rank cast/backward/
fill, the whole 196-case cast population, complete PyTorch coverage, or the
historical full Owner replay. Those are separate gates.


## Current native stop-gradient result

The four-function candidate cold-built with all 65 native tool exits equal to zero. Its executable is 16,715,776 bytes, SHA-256 `5140025edd7d5b3e5b76c6272fca7f14ed0d8d4bddf3351580c2a85a16b1115b`. The complete original highrank196 population now has **28 exact matches out of 196 observations**: all 24 integer-target stop-gradient cases and all 4 no-grad forward cases match every original compared field. The remaining 168 cases retain their complete differences. Both native batches and every post-case audit completed successfully.

Run the extension with `apply_native.py --nondifferentiable-casts` and the same base/output arguments above. Restore the seven exact frozen inputs using `python3 -I -S -B tests/frozen_cast_r50.py --restore-basis build/highrank-basis` before the regression command. Complete observations, differences, checkpoints, original extracted functions and result are preserved in the indexed `tests/highrank_half_r50/evidence/highrank196_nondiff1.xz.b64` bundle. The source/cold evidence and original fourteen limits are preserved separately. An independent record recheck is at `validation/current96-r50/highrank196-record-review.json`.
