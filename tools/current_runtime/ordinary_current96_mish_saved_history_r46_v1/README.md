# Current96 Mish Saved-history query increment

This package applies one HIA function change to the published signed-scalar P1 assembly at commit 692890df34c880fe994b7c7cdf21513958648de2. It changes runtime.hepta, manifest.json and layernorm_interface_r46_v1.hepta. All 28 files in the canonical and matching P1 client libraries remain byte-for-byte identical.

## Apply the source increment

First produce the parent assembly with ordinary_current96_signed_scalar_r46_v1/apply.py. Then run:

```sh
python3 -I -S -B tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1/apply.py --base-assembly build/current96-signed-scalar --output build/current96-mish
```

The output directory must be new. The declared budget is 1,200 seconds and 4 GiB. The entry verifies the complete physical package, reconstructs every logical record, checks both directions of the full 82-file source delta, reruns the original typed 64-unit and 14-limit checks, and emits 82 source files plus the two unchanged 14-file clients. It runs no compiler, native image or Torch process.

## Exact change and existing observations

The only changed function is dropout_saved_failure_source32_r46_v1. Its original 31 blocks remain except for two outgoing edges. Three additional read-only blocks recognize a narrowly guarded history-node path and continue through the existing Saved, private-cache and source-binding checks. The original transform, independent verifier, complete function and owner preimages, full source inverse, original contracts and prior failures are retained.

The recorded original cold build executed all 64 compiler children and one linker under the original limits. The resulting image is 16,457,728 bytes, SHA256 9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43. The package does not claim a new complete SOURCE admission.

All 19 original compatibility groups were executed on this same image with the P1 matching client: 3,918/3,918 comparisons passed. The full 31 actual job authorities, 93 complete control/request/runtime inverses, original comparers, prior six Mish failures and the explicit existing Frac three-frame adapter are preserved.

Six additional executions used the same image and the two P1 clients. Each client matched all 1,464 signed-scalar cases and 444 half-precision boundary cases. Each original 680-input fill run matched the 480 supported inputs and retained 200 unsupported inputs; both original exit-1 outcomes remain failures with explicit gaps. All six original resource budgets, assertion bodies, reference predicates, Owner audits and complete wire replays were preserved.

The portable entry rechecks recorded comparison fields and restores the original evidence. It does not rerun those native tests, replace the original comparers, transfer results from image 411b8f, or assert full PyTorch compatibility.
