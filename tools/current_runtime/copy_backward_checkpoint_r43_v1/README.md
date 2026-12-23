# F32 CopyBackward: exact source60 and public 22-case qualification

This checkpoint contains the cumulative paired multiplication runtime plus native F32 CopyBackward for owned destinations. The public entry actually restored all 60 source files, executed 42 native compiler processes and one linker, matched all 42 objects and the complete final image, and passed all 22 strict comparisons against a frozen, actually executed PyTorch 2.15.0 reference. All 22 also passed the complete 84-word/eight-table ownership checks, lifetime checks, and full wire/owner replay.

The current image is **eefd10202be6f097279a4444d6ff75b153206f6e5ccf7001c3e3eeae1f645247**, 15,118,336 bytes. It contains 3,984 functions in 42 units, uses 32,563 external call relocations, and retains 205 slots of headroom. All 14 resource limits remain unchanged. This is a qualified component checkpoint; the full copy contract and full PyTorch rewrite remain open.

## Run the public build and exact 22-case comparison

Supply the exact HIA tools and a new absolute output directory:

```sh
python3 -I -S -B tools/current_runtime/copy_backward_checkpoint_r43_v1/public/run.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/new-copy-output \
  --inputs-sha256 92aba51cfa2b11ef3f6b8e7c37ff08ba94123f5f94e451da819750d92067f382
```

The compiler must be 729,088 bytes with SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker must be 450,560 bytes with SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. Both tools' complete bytes and nine physical identity fields are checked before and after use. This entry does not rebuild either tool. The earlier original Image16 two-build provenance report is retained in `qualification/TOOL_ORIGIN.json`.

`public/` is a complete independent input package. Its nested `entry/` has its own exact membership and source index. Qualification files are outside those input packages. No historical runtime build chain runs, and the repository's default client is not replaced. The isolated client has the frozen 13 modules, with only the complete `Tensor.copy_` method added relative to the paired baseline. It must not overwrite the separately developed public 14-module client.

The public run reuses the complete frozen Torch reference bytes; it does not claim to rerun Torch. The original reference program, request, process records and outputs are preserved. Both public and original native comparison programs use the same cases, expected results, numerical predicates, error predicates, and owner/replay observers.

## Source change and semantics

Relative to the publicly qualified paired 3,969-function source60, this adds 15 complete functions and changes exactly `command`, `partial_apply_node`, `gradient_direct`, and `incoming_describe`. The 60 target files are restored by the public capsule, and the complete inverse restores all 60 paired files byte for byte. All original function order and owner positions remain unchanged. Complete function texts and unit declaration-prefix changes are under `changes/`; the complete 124,483-byte composition contract is restored from the evidence archive as `changes/CONTRACT.json`.

The native copy graph uses internal kind 63323. It retains the old destination history and the source parent, propagates zero to the old destination history, and propagates the incoming gradient to the source with broadcast reduction where required. The same-root alias case uses the existing native alias representation. The original complete `incoming_merge_edge` function is unchanged. The 22 cases cover self-copy, repeated and retained gradients, nonleaf sources and destinations, strided/expanded sources, noncontiguous owned destinations, broadcasting, empty tensors, released public parents, and shared roots within the qualified F32 domain.

CopyBackward `grad_fn` naming is not implemented or qualified by this image; class 12 is reserved for that later work.

## Same-image regression results

| Obligation | Actual result |
| --- | --- |
| Public source60, original cold43, all native products | PASS |
| Original and public strict CopyBackward controls | 22/22 each; all ownership, lifetime and replay checks PASS |
| Original paired layout controls | 16/16 PASS |
| Paired boundary controls | 24/24 PASS |
| Focused regressions | 192 PASS |
| Original broad suite and supplemental controls | 2,130 + 14 PASS |
| Original 154 controls | 142 PASS / 12 historical refusal assertions FAIL, preserved unchanged |
| Precisely derived domain extension | 32/32 PASS; complete 24 original/new wire prefixes equal |
| Original copy52 observer | 50/52; original result retained |
| Copy52 with complete F32-AD physical-domain extension | 51/52 |
| Original additional AD16 observer | 10/16; original result retained |
| AD16 with the same physical-domain extension | 11/16 |

The 192/2,130/14 and other regression programs ran separately against this exact image and exact source/client binding. They are not silently counted as phases of the public cold43-plus22 wrapper. The original 12 refusal assertions remain failed; the derived 32-case program and its complete inverse are separate evidence. The physical-domain extension preserves the complete old observer for all non-AD cases and dispatches to the already qualified full 84-word/eight-table AD observer only for successful F32 copy graphs.

## Open copy obligations

F64 tracked-source copy and F64 nonleaf-destination rebasing remain explicit unsupported cases. Tracked destination views/CopySlices, cross-dtype and broader dtype/device coverage, and CopyBackward naming are not closed. Four Saved Version error messages still differ from Torch's exact text. The correct RuntimeError/version rejection and all 68 lifetime/wire checks in the extended 52+16 controls are preserved; text differences are not waived. Exact remaining failures and both native/Torch messages are in `QUALIFICATION.json` and the complete original reports.

## Restore execution evidence

```sh
python3 -I -S -B tools/current_runtime/copy_backward_checkpoint_r43_v1/evidence/restore_evidence.py \
  --inputs-sha256 aae8ca1c1643b70d82222eb782b950ca9321744368d45cc79102e35384f7988f \
  --output /absolute/new-copy-evidence
```

This was actually executed and restored all **10,665 files / 122,977,639 bytes**, checking every member byte and exact membership. It includes complete native Copy22 history and final/public runs, the actual Torch reference, all original/extended copy52 and AD16 runs, paired16, boundary24, derived32, original154, source/observer derivations, and full key cold and broad reports. The archive codec grants no additional native qualification.

The earlier 91-file f795/21-of-22 checkpoint is preserved byte for byte under `history/f795-21of22/`, with its original status and recovery helper. The initial public-package syntax rejection is preserved and occurred before any public native execution.

The larger complete raw archive remains at its pinned host location, separately identified by `HOST_ARCHIVE.json`: 26,102 files / 598,972,220 bytes, compressed to 28,326,848 bytes with SHA-256 `7b3d3e293fa0d05c44551ae558d8ee30d8c905b0434afbc777e4c20d70144876`. It includes the full broad raw execution and both cold product trees. That larger archive is **not** claimed to be present in Git. Every file shipped in this scope is listed in `GIT_INPUTS.json`.
