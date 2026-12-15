# Checked Half/BFloat16 SGD add-alpha bounds

This source stage fixes an observed range mismatch in the existing typed SGD
learning-rate and weight-decay add paths. It accepts the exact largest finite
value of the parameter dtype and rejects a larger original binary32 scalar even
when rounding that scalar to Half/BFloat16 would still produce a finite value.

| Dtype | Largest accepted magnitude, raw binary32 |
| --- | --- |
| Half (5) | `0x477fe000` |
| BFloat16 (6) | `0x7f7f0000` |

## Exact source scope

The complete 2275-function parent is pinned to
`f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0`.
The complete 2278-function successor is
`aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad`
(7,111,636 bytes).

Only `tsgd229_update` and `tosgd_wd_gradient` receive a new range check.
Their existing cast-finite predicate, error branch, and complete remaining
bodies are preserved. The composer retains both entire original functions as
inactive aliases and proves a byte-for-byte inverse of the whole parent.
All 2,273 other parent functions remain byte-identical. The single authored
helper and two old-function aliases account for the three added functions.
The composer checks the complete checked-in HIA against `emit.build()`,
function census, changed-function SSA and block arities, external bindings,
and complete input identities again at the end.

`tosgd_checked_alpha(raw_f32_bits, dtype)` returns 0 or 1 without receiving an
Owner or calling `terror`. It checks the complete 32-bit word and the original
scalar's magnitude. Its callers retain the existing finite, nonnegative
configuration domain. This is not a general replacement for every Torch Scalar
conversion: the existing configuration rules for infinity and NaN remain.

The guard executes before parameter writes and before weight-decay temporary
allocation. Defined empty gradients still validate alpha. The existing
None-gradient read-only skip remains unchanged. The original F32 momentum
coefficient multiplication is unchanged; momentum is not an add-alpha input.
No opcode, family marker, allocation/refcount equation, version-writing body,
or old F32 optimizer implementation changes.

## Actual observations motivating the fix

Independent pinned Torch 2.15.0+cpu / AVX2 observations recorded:

- Sixteen weight-decay inputs just above the exact dtype maximum: construction
  and the preceding None-gradient step succeed; the defined-gradient step
  raises RuntimeError, including empty inputs.
- Sixteen learning-rate inputs spanning the exact maximum and its next
  binary32 value: eight exact-maximum steps succeed, and eight next-value steps
  raise RuntimeError. All preceding None-gradient steps remain unchanged.
- The old 2275 image actually accepts the first out-of-range weight-decay input.
  Both owned opcode 72 and functional opcode 229 actually accept the first
  out-of-range learning-rate input. Those failures and their original
  observations are retained separately.

These observations come from
`tests/typed_owned_sgd_weight_decay_v1` and its independently maintained actual
reference collectors. The official installed header
`torch/include/torch/headeronly/util/overflows.h` (SHA256
`9910a13311dbdd4c1573936b0a44c6149c9e158fca0d2952ca18f307115372c1`)
compares the original floating value with the target's lowest/max bounds.
The implementation was checked against that fixed wheel member.

Opcode 72 mode 0 retains its existing atomic status-7 refusal and whole-frame
rollback. Actual Torch can leave an empty optimizer-state dictionary after an
exception with momentum enabled. That exception-state behavior is outside this
stage's atomic API claim and is not treated as a passing parity comparison.

## Build

Supply the exact 2275 aggregate and the fixed native tools. Outputs must be
fresh directories. From the repository root:

```sh
python3 -I -S -B tools/current_runtime/typed_sgd_alpha_checked_v1/compose.py \
  --parent "$PARENT2275" --output "$OUT/composed"
python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime "$OUT/composed/aggregate.hepta" \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name typed-sgd-alpha-checked2278-v1 --prefix hiatalpha \
  --output "$OUT/partition"
python3 -I -S -B tools/current_runtime/linker_image16_v1/portable.py \
  --manifest "$OUT/partition/manifest.json" --source-root "$OUT/partition" \
  --compiler "$COMPILER" --linker "$LINKER_IMAGE16" --output "$OUT/native"
```

The compiler SHA256 is
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`;
the image16 linker SHA256 is
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
The larger linker capacity is required by this source family.

## Checkpoint status

The original source-only checkpoint is retained in
`observed-source-checkpoint.json`. Its native process result was not collected
before the execution environment reset and is not promoted to a successful
build.

After restoring the exact parent and tools from fully checked persistent
artifacts, a new source construction and native cold build completed.
`observed-cold-build.json` binds the exact 2278 source, 41 native units, all
42 successful compile/link processes, and the 8,704,000-byte ELF
`d67a80944e822fbacef1183447de3b1ac339fbbf86b58141ec5163c90cddb689`.
No object was reused. Both process output streams reached EOF.

The complete cold-build checkpoint contains 195 files with 76,483,660 logical
bytes. Every archive member was read back and hashed. The archive
`typed-sgd-alpha-checked2278-complete-cold.tar.gz` is 14,966,722 bytes,
SHA256 `e11ec5c223f7beefc2eae255075bedbcebc0a38e340ee8a0b03fcd3a6d3eac0e`,
and is saved in Library as
`libfile_fde3_f-4a51aa83011c8191b223e73fe0013392_8da960a3c0b48191a74898256d846263`.

These receipts establish a reproducible native build. Successor numerical and
exception-state results belong to the independently maintained test receipts;
no ancestor qualification is transferred here. The whole PyTorch rewrite
remains incomplete.
