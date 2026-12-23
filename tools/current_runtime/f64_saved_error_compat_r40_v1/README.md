# F64 leaf self-multiplication: Saved error compatibility

This package reconstructs and verifies the cumulative HIA image with the published
root64 repair, the 934-function ownership layout, and the bounded Saved-error
compatibility change. The native image is
9e0aa5413eba5accd56e0f296fc8528f7b562478cd1989c0ef094a1c6fa63479.

The change covers tracked F64 leaf self-multiplication with ranks 5 through 64 and
1 through 256 elements. When backward encounters a freed Saved graph or a Saved
Version mismatch, the qualified path preserves the retained output-gradient
effects observed in the separately executed Torch reference. Held old gradient
aliases and the leaf gradient remain subject to the original checks.

## Native and frontend changes

Two complete HIA functions change: partial_command and its only caller,
dtype_original_object_command. The internal partial_command signature gains a
final u64 frame-command count. The new leaf path requires exactly one command in
the complete request frame before performing capture. Multi-command attempts
fail atomically with status 7; the old partial fallback and opcode 57 remain
byte-identical. The ownership layout, all other 3961 function bodies, support
owners, and all fourteen compiler/linker/stack limits remain unchanged.

The Python compatibility client changes only _tensor.py: one slot and the
_binary/backward methods route a successfully created bounded leaf result to
the native partial path. No tensor arithmetic is implemented in the client.
The other twelve modules are byte-identical. CLIENT_DERIVATION.json contains
the complete before/after module and exact reversible edits.

The source transform changes five of sixty source files: runtime.hepta, its
owning unit21, manifest.json, _tensor.py, and the plain thirteen-module
CLIENT_INPUTS.json. CONTRACT.json binds every byte of all sixty files,
all function owners and their order, both complete functions, the manifest
change, and the original/current client maps.

## Reproduction

Use an unoptimized Python interpreter with -I -S -B. The repository must contain
the pinned public predecessor packages and the native compiler/linker binaries
must match INPUTS.json. The --basis-source directory is the complete sixty-file
tracked-view source accepted by the published root64 package; see
../f64_leaf_selfmul_joint_r40_v1/README.md for that predecessor restoration.

Run the complete entry with absolute paths:

    python3 -I -S -B /ABS/REPOSITORY/tools/current_runtime/f64_saved_error_compat_r40_v1/run.py \
      --repository /ABS/REPOSITORY \
      --basis-source /ABS/TRACKED_VIEW_SOURCE60 \
      --output /ABS/FRESH_OUTPUT \
      --compiler /ABS/stack-module-compiler \
      --linker /ABS/stack-linker-session \
      --inputs-sha256 INPUTS_JSON_SHA256

Read the exact INPUTS.json SHA-256 from PUBLICATION_STATUS.md. The output
directory must not exist. Optional --parent-package and --capacity-package
accept separately located, byte-identical pinned predecessor packages.
Optional --evidence accepts the complete existing public regression evidence;
otherwise the original dependency restorers reconstruct it.

The entry restores the original regression basis and root64 source, applies and
reverses the capacity layout, applies and reverses this complete compatibility
transform, compiles all 42 modules, and links a fresh image. It then runs all
76 existing specialty cases, 16 error-effect cases containing 40 error attempts,
16 transaction cases, the 192 focused cases, and the original 2130 numerical
cases plus 14 declared protocol cases on the same image and selected client.
The original numerical population checks 358756 fields across 2134 native
sessions. Every specialty result retains complete lifetime and wire replay
checks; the error suites also retain all 84 descriptor words, all eight
resource tables, and complete owner-byte replay.

For only the reversible source transform:

    python3 -I -S -B /ABS/PACKAGE/apply.py \
      --basis /ABS/CAPACITY_SOURCE60 --output /ABS/NEW_SOURCE60 \
      --inputs-sha256 f688fa9d03c0ffbdd0916bc10264882b7573afe12f91388d512359a0628aebd1

Add --reverse with NEW_SOURCE60 as the basis to reproduce every byte of the
published capacity predecessor. A transform alone grants no native test credit.

## Observations and scope

The two terminal error assertions in leaf16 are explicitly corrected against
actual-torch-reference.json: the native transport now reports semantic failure
through the partial payload, and retained output capture produces a fresh
gradient object. The complete old program, exact reversible correction, and
the independent reference are retained under controls/all76/leafmul16-v1.
The original successful numerical checks, nonterminal refusal checks, held
alias checks, and original192/2130/14 numerical/protocol expectations remain
unchanged. REGRESSION_BINDING_DERIVATION.json changes only three explicit input
root bindings from the independently executed cumulative controller.

The frozen reference contains 16 Torch cases and 40 observed RuntimeError steps.
The public native rerun consumes those pinned observations; it does not claim
to execute Torch again. The reference was produced by Torch 2.15.0+cpu in the
recorded reference environment. Runtime replay is recorded separately from
the independent numerical reference.

The image has 3963 functions and 32276 external calls, leaving 492 entries under
the unchanged limit. QUALIFICATION.json and the complete public reports identify
the actual execution. Original development build receipts remain under bindings;
the fresh build receipt has its own path-dependent bytes and is verified against
its actual cold-build report. The exact 42 objects, image, aggregate source, and
manifest are pinned independently.

This qualified feature scope does not close the seventeen whole-PyTorch
integration gates or promote the default runtime. Accelerator, distributed,
compiler/export, platform, API, and remaining semantic coverage retain their
repository gate status.
