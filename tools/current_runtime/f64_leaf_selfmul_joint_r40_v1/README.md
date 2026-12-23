# F64 leaf self-multiply, external gradients and preserved view roots

This cumulative HIA source change extends the qualified tracked-view image with leaf self-multiply at ranks 5 through 64, including propagation into the leaf gradient, released public parent handles, and no-grad mutation while a multiply graph retains the leaf.

Four whole native functions change from the published tracked-view parent. No helper is added or relocated. The other 3959 functions and all fourteen compiler limits remain unchanged. The candidate has 3963 functions in 42 source units and 32701 external calls (67 below the existing limit). The fourth change affects only the legacy final block of `to_strided_view`; compared with the previously qualified leaf-self-multiply image, all other 3962 functions remain byte-identical.

## Concrete defects and fixes

The preceding image rejected all six computed self-multiply gradient-seed cases with status 7. The first leaf implementation passed those six cases, but two of sixteen added mutation/lifetime controls showed no-grad fill being rejected with status 9. The final change preserves the existing mutation admission and additionally validates a multiply-owned leaf through the full self-multiply-parent validator; contiguous layout, the element bound, full ownership audit and clean state remain required. Both previous failure reports are retained.

The computed-seed cases use six frozen observations from an actual pinned PyTorch installation, including an existing seed gradient, a released seed parent public handle, two target backwards and later backward on the seed's own graph. The native observers do not import Torch. The original independent run.py helper, original sixteen view controls, ten seed controls, six tracked-leaf seed controls, six tracked-view seed controls and sixteen repository self-multiply controls remain unchanged. Sixteen additional leaf controls use the same independent exact-rational binary64 oracle, explicit handle revocation and complete wire replay.

## Preserve the actual root of strided views

The original independent F64 structural observer found descriptor word 8 (byte offset 64) being overwritten with the new view handle instead of retaining the true storage root. The legacy final `b24` block of `to_strided_view` performed that overwrite after construction. Its complete preceding function bytes and tracked-construction path remain unchanged; the corrected final block returns the constructed descriptor directly. The source inverse and exact original/final whole functions are included. This change removes three external calls without changing owner placement, input admission, numerical expectations or any of the 84 descriptor comparisons. Original failure and corrected full-population execution are qualified separately; the execution reports identify their exact images.

## Open PyTorch error-side-effect difference

The repository self-multiply controls require atomic refusal: existing output retained gradients remain unchanged after a saved-version or released-graph refusal. Direct PyTorch observation showed that a Saved Version error can replace and accumulate the output retained gradient before raising, while preserving the leaf gradient and previously held output-gradient aliases. This package retains the current repository refusal contract; it does not claim PyTorch parity for those error side effects. The failed initial observation assumption, corrected observation program and complete actual-PyTorch evidence are included. A separate compatibility change must reconcile this difference and its tests.

The bounded self-multiply path also retains the existing finite-contribution and 256-element admission scope. Passing this package does not close all PyTorch operators, autograd transformations, devices or the seventeen full rewrite gates.

## Reproduce

Use the exact sixty-file source output from the published parent namespace `tools/current_runtime/f64_tracked_view_seed_r40_v1` as `--basis-source`. The parent can be reconstructed with its own published `restore.py`; every parent byte and the paired thirteen-module frontend are checked here.

Run this package's `run.py` with unoptimized `python3 -I -S -B`, providing `--repository`, `--basis-source`, a fresh `--output`, the pinned `--compiler` and `--linker`, and the full SHA-256 of `INPUTS.json` via `--inputs-sha256`. The optional `--evidence` accepts the already-restored original regression evidence; omitting it restores that published evidence through its original entry points.

The entry reconstructs all sixty source/frontend files, verifies the full inverse of the four-function change, compiles all 42 modules and links afresh, then runs 76 independent numerical/lifetime/wire controls, 192 focused checks, and the original 2130 numerical plus fourteen protocol cases. Original numerical comparators and expectations remain unchanged. Each result is bound to one identical native image, runtime and manifest. Final qualification reports record actual execution; source-only preparation is not acceptance.

The default runtime and full rewrite acceptance remain unchanged.
