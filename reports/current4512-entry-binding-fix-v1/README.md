# Current4512: exact entry binding repair and native compiler comparison

The original full build stopped at its 26th compiler child, `scan3920v1_24`, with exit 2 and empty stdout/stderr. Its first 25 children had completed, and its linker did not run. The earlier failure remains in `reports/current4512-original-native-failure-v1/`; this directory does not rewrite that record.

The changed `sgd_scalar64_command_v1` definition had five stale formal names in its function header. Its declared entry was already `rankn_dispatch`, whose parameters were `v4r`, `v4o`, `v4s`, `v4rec`, and `v4at`. The header still named `sv3_r`, `sv3_o`, `sv3_s`, `sv3_rec`, and `sv3_at`. The original compiler requires the function formals to match its entry block.

`tools/current_runtime/current4512_entry_binding_fix_v1/prepare.py` changes only these five header identifiers. It binds the entire original unit, records the entire before/after function, preserves every body byte, and verifies an exact full-unit inverse. The parameter types and order, return type, effects, entry label, imports, exports, instruction count and block count remain identical. This is an entry binding repair; no native semantic-equivalence result is claimed for the invalid original source.

## Actual original-versus-repaired compiler execution

The fixed two-variant plan ran the same original native compiler against the two complete unit inputs. Each variant was a fresh child process with an empty `PATH`, a 120-second timeout, complete stdin/stdout/stderr capture, EOF collection and process-group cleanup. The outer H process retained 600 seconds and 4 GiB. The original 14 build limits are present unchanged in `REPORT.json` and in the runner.

| Variant | Input bytes | Observed exit | Stdout bytes | Stderr bytes |
| --- | ---: | ---: | ---: | ---: |
| Original complete unit24 | 239,787 | 2 | 0 | 0 |
| Formal-only corrected complete unit24 | 239,777 | 0 | 299,944 | 0 |

Both processes reached stdout/stderr EOF, were reaped and left no process group. The original failure was reproduced in 0.007817976 seconds; the corrected compiler finished in 0.167368812 seconds. No automatic retry, linker or application execution occurred in this comparison.

The original unit SHA-256 is `5e3a086bb7400196868665e4fe474cd5ea6d9479718c8465cb8d7a7e3006f88d`. The corrected unit is `05a8e898f1c134ea57763525ed19a5e31199bda6e6edd1e30f13b9d421b638c2`. The emitted x86-64 relocatable ELF object is `f0251313dfae2f2f0a7de461b819e64cf18e62d84f445430b41f6d38ad9e41d6`. The unchanged compiler is 729,088 bytes, SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.

## Complete custody and reproducibility

`COMPLETE_FOCUSED_RECORDS.zip` contains all 13 focused-run members, including both complete compiler requests, all stdout/stderr bytes, both process records, the original fixed-input manifest, the exact runner/preparer, the full function patch and final report. Its 808,626 decoded bytes were fully read back independently on ai395 and the local executor. The archive is 144,129 bytes, SHA-256 `556b039b3d5060ec50f1da0583d801aa323d83ee9ff6ac66b7f046fb6ec013c9`; every member has its byte size, SHA-256 and intrinsic Git blob SHA in `CUSTODY_INDEX.json`.

`SOURCE_DIAGNOSTIC.original.json` and `SOURCE_DIAGNOSTIC.corrected.json` preserve the additional original operand/CFG checker observations for all 84 unit definitions. The original version had precisely the formal/entry identity refusal; the corrected version passed all 84 definitions. This check does not replace the actual native compiler comparison.

To reproduce with the original compiler and complete original unit from the archive:

```sh
python3 -I -S -B tests/current4512_entry_binding_v1/compile_pair.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --unit /absolute/path/to/original_complete_unit24/stdin.hepta \
  --preparer /absolute/path/to/tools/current_runtime/current4512_entry_binding_fix_v1/prepare.py \
  --output /absolute/path/to/new-focused-output
```

All pins and the original two expected compiler exits are checked by the runner. The output must be new. The executable compiler must match its fixed SHA; this package does not rebuild or replace it.

This evidence closes the observed unit24 entry-binding compiler refusal. It contains two compiler processes, and it does not substitute for the original full 64-compiler/one-linker build, the complete SOURCE admission, Owner qualification, public-API numerical qualification or a complete PyTorch rewrite. A separately pinned successor combines the repair with the F64 sorting cache and the actual-current-source `where` function repair; its full build and same-source tests retain their own records.
