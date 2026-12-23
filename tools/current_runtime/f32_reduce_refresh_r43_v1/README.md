# Refresh ordinary F32 views before allocating reduction results

This component fixes backward through an ordinary `narrow` or `as_strided` view after its shared data is modified through a detached alias. The HIA `reduce` function now refreshes the input history before allocating the result of a gradient-enabled scalar `sum()` or `mean()`.

## Qualified implementation

The parent is [F32 partition groups at 8f83ff4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8f83ff4c48def5ce10e4fa7620b6970a898114e7). Only `reduce`, its existing `scan3920v1_19` compilation unit, and the aggregate source/manifest change. All 3,974 function positions, all original imports and exports, and all 14 native limits remain unchanged. The source transformation checks a complete inverse for every one of the 60 parent files.

The native image is 15,093,760 bytes with SHA-256 `0102c7277d89fff6e42080790bfbc97bec31bf840f7dd9d99ba8dd75e0327e9a`. Both the first build and the independent public entry execute all 43 native build processes. All 42 independently compiled objects and the complete image are byte identical. Actual ELF relocation count is 32,476, within the unchanged 32,768 limit.

## Why the change is needed

The prior implementation allocated a sum output with history order 4, then refreshed its input view while recording the result. That refresh created order 5. The output therefore referenced a parent whose history was newer than itself, and `partial_mark.b17` correctly rejected the invalid ordering with native status 9. A dedicated diagnostic image localized both original failures to that exact check. Whole owner snapshots confirmed that the rejected operation preserved its input bytes.

The fix moves refresh to the validated F32 reduction path before `tnew`. It checks the refresh result before allocating anything. Gradient-disabled execution retains its original path. The backward ordering checks, history capture guards, and production error codes are unchanged. Diagnostic images are explicitly excluded from production qualification.

## Actual tests on this image

| Suite | Passed | Complete native frames |
| --- | ---: | ---: |
| Original partition numerical/gradient comparisons | 177 / 177 | 33,977 |
| Protocol controls with the previously documented public error observer | 30 / 30 | 928 |
| Original stale-view suite, including both ordinary failures | 14 / 14 | 657 |
| Additional real-Torch ordinary reduction matrix | 32 / 32 | 1,344 |

The additional matrix covers both view types, sum and mean, leaf and multiplication results, enabled and disabled gradient modes, and one or two detached-alias mutations. It compares exact result and gradient bytes, shapes, strides, offsets, versions, gradient flags and leaf status against the locked actual Torch 2.15.0 build. Enabled cases also check the actual internal parent/output history order, followed by native audit and clean EOF.

Its first run preserved a 16 / 32 failure: the supplemental observer initially treated a public handle slot as an internal descriptor index. The corrected observer resolves the live kind-1 owner row, validates its generation, reads the descriptor index from row field 6, then checks all public descriptor binding fields before reading history order. The 32 case specifications and all numerical, gradient, history and cleanup assertions are unchanged. Both complete runs and the exact reversible observer edit are retained.

## Reproduce the source and cold build

First restore/build the parent through `tools/current_runtime/f32_partition_groups_r43_v1`. Pass its complete 60-file candidate to this component:

```bash
python3 -I -B -S build.py \
  --parent /absolute/path/to/f32-partition-build/source/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-reduction-build \
  --inputs-sha256 6bfaee32b454dd04efc80ea26f63af89d25775a48f988ee9f8c09906ce98786a
```

The supplied compiler/linker must match the exact pins in `EXPECTED.json`. No prebuilt image or object cache is used. The public Python client contains the same 14 complete modules as the qualified parent.

Run the additional matrix with the locked actual Torch Python:

```bash
/absolute/path/to/torch-python -I -B tests/run_ordinary_reductions.py \
  --binary /absolute/path/to/fresh-reduction-build/native/heptatorch \
  --bindings /absolute/path/to/fresh-reduction-build/source/client \
  --output /absolute/path/to/fresh-ordinary32-output \
  --inputs-sha256 46f9a1ef1e1936af127899d5ccaccfecdec9be5c1c66ba0ae19fc315429c274c
```

The original three test files are included under `tests/tools/current_runtime/view_partition_aggregate_v1`, with their oracle lock and previously published protocol observer derivations. Their `--binary`, `--bindings` and `--output` arguments use the same native/client paths.

## Evidence and remaining integration

`evidence/packed/INDEX.json` binds 95 complete members, including both full 32-case reports and owner snapshots, all three original test reports, full changed-unit before/after source, the 3,974-function census, cold process records and diagnostic observations. Decode each listed Base64 chunk in order, concatenate the decoded gzip bytes, verify the gzip and tar pins, and verify every extracted member against its indexed pin. The complete tar is 5,703,680 bytes; compressed size is 540,733 bytes. Raw wire streams outside this package remain operator artifacts and are not represented as published here.

This component closes the two original ordinary-view failures on its stated parent. Later SGD, CopyBackward and F64 partition components require same-image composition and qualification. It does not promote the repository default runtime or claim completion of the full PyTorch rewrite.
