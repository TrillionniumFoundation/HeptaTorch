# Refresh both ordinary F32 view operands before binary allocation

This component fixes backward through add, subtract, multiply and divide when an ordinary F32 view was modified through a detached alias before the operation. Both input histories are refreshed before creating the result node.

## Implementation

The parent is [ordinary reduction refresh at 96428016](https://github.com/TrillionniumFoundation/HeptaTorch/commit/96428016b037e558e7a93a3b8d233df262111722). The modified HIA function is `f64_previous_binary`, the existing F32 core reached after dtype dispatch. Its validated F32 path refreshes the left and right operands in order when gradient mode is enabled. Both refreshes must succeed before result allocation. Gradient-disabled execution retains the existing path.

Only that function, its `scan3920v1_05` unit and the aggregate source/manifest change. The unit imports the existing `to_view_refresh` ABI. All 3,974 function positions and every original import/export remain intact. The unit has 8,110 instructions, an increase of 10. All 14 build limits are unchanged. The source producer validates the complete forward transformation and inverse for all 60 parent files.

The image is 15,097,856 bytes, SHA-256 `69e6a707dc5dc3ccba7a868303eff537595fe0011f033b2eb28ca190f825ae26`. Both the original and independent public cold builds execute 43 native processes. All 42 objects and the complete image match byte for byte. Actual ELF external relocation count is 32,479, within the unchanged 32,768 limit.

## Actual tests on this image

The parent consumer matrix preserved 16 backward failures involving the four binary operations. Its other 16 consumer cases passed. The complete baseline remains in the evidence archive.

| Suite | Passed | Native frames |
| --- | ---: | ---: |
| Original partition comparisons | 177 / 177 | 33,977 |
| Original admitted protocol controls | 30 / 30 | 928 |
| Original stale-view suite | 14 / 14 | 657 |
| Ordinary consumer matrix | 32 / 32 | 1,188 |
| Left, right and both stale operands | 48 / 48 | 2,656 |
| Ordinary reduction matrix | 32 / 32 | 1,344 |

The consumer matrix covers narrow/as_strided, leaf/multiplication bases, and add/sub/mul/div/neg/clone/reshape/transpose. The operand-position matrix covers all four binary operations and checks both leaf gradients. The reduction matrix retains enabled/disabled gradient modes and one/two alias mutations.

All three matrices compare exact value and gradient bytes, shape, stride, offset, version, gradient flags and leaf state with the locked actual Torch installation. They require native audit, successful exit and clean EOF. The public test runner independently repeats all 112 cases against the public cold image. Complete reports and actual durable process records are included.

## Reproduce

Restore/build the parent through `tools/current_runtime/f32_reduce_refresh_r43_v1`, then supply its complete 60-file candidate:

```bash
python3 -I -B -S build.py \
  --parent /absolute/path/to/reduction-build/source/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-binary-build \
  --inputs-sha256 b62cb4b41302dfc7f5d9679385700124f4fb82bd18ea67da9444e97d46515d76
```

The supplied compiler/linker must match `EXPECTED.json`. The public entry uses the same 14 complete client modules and rebuilds every native object.

Run the actual Torch matrices with the locked Torch Python:

```bash
/absolute/path/to/torch-python -I -B tests/run_stale_views.py \
  --suite positions \
  --binary /absolute/path/to/fresh-binary-build/native/heptatorch \
  --bindings /absolute/path/to/fresh-binary-build/source/client \
  --output /absolute/path/to/fresh-positions-output \
  --inputs-sha256 e462fafe42bd450a44dbb595df3a56f33f246970eb0db0452d3012f6e48c07d4
```

Run `--suite consumers` and `--suite reductions` with separate fresh output directories. The runner binds EXPECTED.json, workers, observer, oracle lock, image and all client modules. Original test entries are under `tests/tools/current_runtime/view_partition_aggregate_v1`.

## Evidence and integration

`evidence/packed/INDEX.json` binds 338 complete members: the baseline failure, full direct-case reports and owner snapshots, original-suite reports, changed-unit inverses, function census and cold records. Decode the Base64 parts in order, validate each encoded/decoded pin, concatenate the gzip bytes, then validate the complete gzip, tar and every member. The tar is 6,901,760 bytes; gzip is 756,871 bytes. Complete public-entry reports are also included separately. Raw wire directories remain recorded operator artifacts.

This closes the observed F32 binary stale-view failures on the stated parent. Same-image integration with SGD, CopyBackward and F64 partition changes requires its own qualification. The default runtime is not promoted; full PyTorch rewrite completion remains open.
