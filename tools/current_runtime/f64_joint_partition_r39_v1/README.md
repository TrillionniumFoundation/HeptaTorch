# F64 merged into the SiLU, resize_, and GELU source union

This package reconstructs the exact 3,878-function HIA source union from the pinned 3,873-function parent published in commit 1e31dc467546407ada3a00dee8703d4dab8fafa9. It applies the public F64 scalar-broadcast VJP correction, adds its five helpers, and redistributes complete functions across 34 compilation units. All other 3,872 existing function bodies remain byte-identical.

## Restore

First materialize the parent with `../resize_gelu_joint_source_r38_v1/restore_source.py` and its documented three-stage public source chain. Use the resulting `materialized/03-gelu-v3-union` directory below:

```sh
python3 apply.py --base /absolute/path/materialized/03-gelu-v3-union --output /absolute/path/f64-joint-source
```

The output path must be absent and its parent must exist. No network, compiler, or PyTorch is invoked by this source restoration. The carrier contains the exact changed function, helper bodies, before/after manifest, whole-function placement order, and every old unit prefix needed for the complete inverse.

The restorer verifies the pinned builder and inspector, every parent source, all carrier members, the 3,878 complete function bodies, and the exact reconstructed output hashes. It also reconstructs the old runtime, manifest, and all 33 original units and checks full equality.

## Capacity

| Item | Before F64 merge | Direct same-unit merge | Repartitioned union |
| --- | ---: | ---: | ---: |
| Core functions | 3,873 | 3,878 | 3,878 |
| Compilation units | 33 | 33 | 34 |
| External source calls | 32,713 | 32,733 | 32,643 |
| Remaining call slots | 55 | 35 | 125 |
| Unit 09 function table | Admitted | 261, exceeding 256 | Admitted |

All 14 original compiler and linker limits remain unchanged. The bounded placement search preserved complete function bodies and reduced cross-unit calls by 90 relative to the direct merged assignment. It does not claim a globally optimal partition.

## Qualification scope

The source restoration and full inverse are verified in `validation/public-source-replay.json`. Source-level capacity and placement details are retained alongside it. Native cold builds and merged-frontend regressions require separate evidence before any product promotion. The 17 full PyTorch contract gates remain HOLD; this package does not mark the complete PyTorch rewrite finished.
