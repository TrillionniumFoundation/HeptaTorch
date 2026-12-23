# HIA module layout with 511 external-call slots available

This package reorganizes 934 whole functions across the existing 42 HIA source units. It starts from the published F64 leaf self-multiply and restored-view-root source at commit `1fb11b28e849cf9b287fbdb48d29faeb0c233e11`. The complete aggregate runtime stays byte-identical: 13,102,851 bytes, SHA-256 `e88352e0e1cc3e61fa2fa4990c3ea023f25e186543e43ab3a63db8e53630943d`.

The layout reduces native external calls from 32,701 to 32,257. This makes 511 slots available under the unchanged 32,768-call limit, an increase of 444. It preserves every complete function body, all 3,963 function ABIs, the thirteen frontend modules, and all fourteen compiler limits. Unit order, declarations, imports and manifest hashes are bound to the explicit layout recipe. The reverse entry reconstructs every one of the sixty predecessor source/frontend files exactly.

## Reproduce the native result

Run `run.py` with unoptimized `python3 -I -S -B`. Supply `--repository` pointing to a checkout containing this package and its pinned dependencies; `--basis-source` pointing to the exact sixty-file output of `tools/current_runtime/f64_tracked_view_seed_r40_v1`; a fresh `--output`; the pinned `--compiler` and `--linker`; and the complete SHA-256 of this package's `INPUTS.json` via `--inputs-sha256`.

The entry reads the exact prior `tools/current_runtime/f64_leaf_selfmul_joint_r40_v1` package, invokes its unchanged four-function restore, applies the layout forward and backward, compiles all 42 modules and links a new image. It then executes the original 76 numerical/lifetime/wire controls, 192 focused checks, and 2,130 numerical plus fourteen protocol cases. The numerical runners, comparators and expectations are unchanged. The optional `--parent-package` accepts an exact local copy of the pinned parent package; `--evidence` accepts the already-restored original regression evidence. Omitting them uses the repository parent and the published evidence restoration entries.

For source-only reconstruction, invoke `layout/apply.py --basis <pre-layout60> --output <fresh-candidate> --inputs-sha256 <layout-INPUTS-SHA256>`. Add `--reverse` to reconstruct the predecessor. The layout input digest is distinct from the enclosing reproduction input digest. Source-only results do not count as native qualification; `QUALIFICATION.json` records the actual cold build and regression results.

## Remaining acceptance work

This layout change preserves the prior runtime semantics. The separate saved-version/released-graph error-side-effect compatibility work is still open for this image. Current composite source admission and full original structural populations are qualified independently; they are not inferred from these regressions. The seventeen full PyTorch rewrite gates and default-runtime promotion remain open.
