# Executed expanded native qualification

The exact native image has 4041 functions, 42 units and 19986 external calls. All reports in CHECKPOINT.json refer to SHA-256 `c648e3768bbdc6534a249080a83c1ef994b3d3dbde8715fb4c2c6d360f491990` (15257600 bytes).

## Public rebuild and 103-case replay

Start from the exact parent candidate produced by `native_local_getw_r43_v1/apply.py`, as described in README.md. Use fresh absolute output paths:

```sh
python3 -I -S -B tools/current_runtime/native_local_getw_expanded_r43_v1/build.py \\
  --parent /absolute/local-source/candidate \\
  --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session \\
  --output /absolute/expanded-cold \\
  --inputs-sha256 44fed2b9d5acae991c7a14844e009acb124b5b30e547e577793206fd54a3f7ca
python3 -I -S -B tools/current_runtime/native_local_getw_expanded_r43_v1/tests/run.py \\
  --cold /absolute/expanded-cold --output /absolute/expanded-tests \\
  --inputs-sha256 794857d47c159dcd954a86db3c3eea9e3cddbe3d53ce2e9386604ac3a2a813d5
```

This exact public entry was executed with 43 new native compiler/linker processes, 42 byte-identical objects and all 103 semantic/protocol cases. All 94 rejection rollback checks, lifetime checks and independent wire/owner replays passed. The source producer reconstructs every complete body and proves all 60 source-file inverses. Original owner positions and exports remain intact; exactly 32 new helper exports are added, as required by the original validator.

## Additional actual executions on the same image

| Original family | Passed population |
| --- | --- |
| F32 partition, protocol and stale ownership | 177 + 30 + 14 |
| F32 ordinary consumers, positions and reductions | 32 + 48 + 32 |
| F64 selection, owner, protocol and original regression | 234 + 16 + 16 + 72 |
| SGD, protocol and original controls | 82 + 25 + 52 |
| no-grad and grad_fn | 156 + 64 |
| Low-rank updates and fresh native replay | 48 + 48; 4000 frames and 196 full owner snapshots |
| Original focused numerical/alias/fill families | 192 |
| Original broad numerical and protocol families | 2130 + 14; 2134 sessions and 358756 numerical fields |

These are overlapping test families, not a unique total. The complete reports and reversible controller changes are included under `proof/` and `regression_bindings/`. The broader controllers retain their original historical dependency paths; this package's standalone command reproduces the source/cold build and public 103-case suite. Full broader raw histories are retained by the producing jobs, rather than duplicated here.

The first broad execution passed original2130 but stopped the focused branch at a missing frozen reference file. `proof/BROAD_FIRST_FAILURE.json` preserves that result. The published alias archive was restored in full, including the exact 16342726-byte reference with SHA-256 `ed26e769b89a7cf359091db66479b0fe0a47ca8dfda509de5eaf35e25db67d83`. A separate fresh focused192 execution changes only two CLI/path bindings and one index pin; all other 226 package files and all numerical/owner/wire assertions are unchanged. It passes all 192 cases.

The component is based on the published local-getw selection/group branch. The Saved/Copy cumulative merge, original35 qualification, default promotion and complete PyTorch API remain separately tracked. `PACKAGE_INPUTS.json` pins every package file except itself.
