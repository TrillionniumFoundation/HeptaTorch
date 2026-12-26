# Current96 Mish saved-history increment

This increment closes the six Mish saved-history query differences observed in the earlier cumulative run. The combined native image passes all **3,918 original comparisons in 19 groups**, using the signed-scalar P1 client and the original comparers.

The parent is commit [692890df34c880fe994b7c7cdf21513958648de2](https://github.com/TrillionniumFoundation/HeptaTorch/commit/692890df34c880fe994b7c7cdf21513958648de2). The [portable package](../tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1/) contains 847 physical files, 23,205,610 bytes, and 460 logical source and execution records.

## Change and source identity

Only `dropout_saved_failure_source32_r46_v1` changes. The original query did not recognize a history-node form encountered by Mish. The repair changes two outgoing edges and adds three read-only blocks that recognize that form under explicit ownership, lifetime, dtype, rank, and clean-field guards. It then continues through the existing Saved, private-cache, and source-binding checks.

The independent verifier checks all 31 original blocks, the three added blocks, complete typed edges and SSA definitions, unchanged calls/imports/exports, all other owner functions, and the complete forward and reverse transformation. The added blocks call only `getw`. They do not mutate, allocate, retain, or release state.

Exactly three source files change:

- `tools/current_runtime/source/runtime.hepta`
- `tools/current_runtime/source/manifest.json`
- `tools/current_runtime/source/units/layernorm_interface_r46_v1.hepta`

The full source tree still contains 82 files and 64 typed units. Its counts are 4,415 functions, 44,830 blocks, 210,314 instructions, and 24,275 external calls. Both canonical and matching P1 client libraries retain their complete original 14 files.

## Actual native build

The original compiler built all 64 objects from source, followed by one original linker process. All 14 limits remain unchanged, with a 120-second limit for each child process. No object from an earlier build was substituted.

| Property | Exact value |
| --- | --- |
| Native image bytes | 16,457,728 |
| Native SHA-256 | `9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43` |
| Compiler SHA-256 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Linker SHA-256 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |
| Changed object | `layernorm_interface_r46_v1` |
| Other objects | All 63 match the preceding storage build |

The complete build report and process records are restored by the package.

## Same-image behavior

Every row below was executed on the exact image above.

| Original population | Cases passed |
| --- | ---: |
| Adam | 96/96 |
| Convolution | 300/300 |
| ELU | 410/410 |
| Frac | 168/168 |
| Hard activations | 252/252 |
| Hardsigmoid | 160/160 and 32/32 |
| Hardswish | 160/160 and 32/32 |
| Error messages | 42/42 |
| Mish | 152/152 |
| Normalization | 494/494 |
| PReLU | 272/272 |
| Root operations | 324/324 |
| Saved-state behavior | 32/32 |
| Shrink | 392/392 |
| Softplus | 200/200 |
| Softsign | 200/200 |
| Tanhshrink | 200/200 |
| **Total: 19 original groups** | **3,918/3,918** |

All 31 actual jobs ended with complete output and exit code 0. Their 93 complete controller/request/runtime-request transformations, original resource limits, full comparison rows, Owner checks, and fresh wire replays remain available. The existing finite Frac three-frame adapter and error-message provenance adapter are preserved explicitly.

Additional executions on this same image checked both P1 clients:

| Population | Canonical | Matching |
| --- | --- | --- |
| Signed integer scalar boundaries | 1,464/1,464 | 1,464/1,464 |
| Half-precision boundaries | 444/444 | 444/444 |
| Original 680 dtype fill inputs | 480 matched, 200 unsupported | 480 matched, 200 unsupported |

The two original 680-case runs retain exit code 1 and their explicit unsupported rows. This increment preserves the observations made on `9b606d…`; later datatype implementations have their own source, image, and execution records. The original six Mish failures also remain in the package.

## Reproduce the portable assembly

Produce the signed-scalar parent with the [published P1 entry](../tools/current_runtime/ordinary_current96_signed_scalar_r46_v1/README.md), then run:

```sh
python3 -I -S -B tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1/apply.py \
  --base-assembly build/current96-signed-scalar \
  --output build/current96-mish
```

Use a new output directory. The entry checks the complete package membership, all compressed and original byte identities, the original source transform and verifier, both directions of the complete source delta, the original typed 64-unit checks and 14 limits, and the complete two client trees. It emits `source82/`, `client14/`, `canonical-client14/`, `records/`, `ASSEMBLED_FILES.json`, and `REPORT.json`.

The declared CLI was actually run under 1,200 seconds and 4 GiB and ended with exit code 0, 234 stdout bytes, and zero stderr bytes. Its output matches all 110 expected files. The CLI reconstructs source and recorded evidence; it does not launch the compiler, native image, or Torch.

The [workflow](../.github/workflows/current96-mish-saved-history-r46.yml) runs the published base, storage, P1, and Mish assembly stages. It preserves the first three stage budgets and uses the declared 1,200-second/4-GiB budget for Mish. Local syntax and budget checks completed successfully; hosted CI has its own run result after publication.

## Evidence and acceptance

[ASSEMBLY.json](../validation/current96-mish-saved-history-r46/ASSEMBLY.json) records independent root verification of the physical package, complete source and client identities, actual CLI authority, all 31 jobs, all 93 inverses, all 19 complete comparisons, and six same-image datatype executions. `ARTIFACTS.json` maps every original path and byte identity to a portable logical record; `PACKAGE_MANIFEST.json` covers the physical files.

The combined image has no new complete SOURCE admission in this increment. The full project still targets the frozen 2,590 native declarations, 688 derivative declarations, and 17 complete subsystem contracts. Finite comparison results retain their populations and do not substitute for full-contract qualification.
