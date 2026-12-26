# Current96 complex32 and float8 increment

This increment completes the remaining 200 dtype cases in the original 680-case fill population for each client. It adds native complex32 and four float8 storage representations, fill conversion, and scalar item decoding to the published Mish endpoint.

## Source and native identity

| Property | Exact endpoint |
| --- | --- |
| Frozen source base commit | `5f76c05d8e50e6dfbf9a4c8c47c6598bfc827a0b` |
| Parent package tree | `4ffabb7bc37c261b1c278ac002c75788cfeea244` |
| This package tree | `82f433901303eb8fc1b37455e7e05c4062a8b5e9` |
| HIA program | 4,415 functions; 44,880 blocks; 210,595 instructions; 24,280 external calls |
| Source and clients | 82 source files; 64 typed units; two distinct 14-file clients |
| Changed implementation | Seven existing HIA functions in five existing owners |
| Native image | 16,470,016 bytes |
| Native SHA-256 | `0387ac47ad90dc1be9f43351cd18f0540fe954d4ba69a130010170a40e7ac508` |
| Original cold build | All 64 compiler processes and the linker succeeded; five objects changed and 59 remained byte-identical |

The changed functions are `dtype_width`, `typed_from_wire`, `rankn_fill_word_valid`, `rankn_fill_tensor`, `rankn_views_geometry_valid`, `scalar_float_fill_convert`, and `scalar_float_fill_command`. The module DAG, import/export signatures, function ABIs, and fourteen build/resource limits remain fixed. The final item overlay changes exactly 127 bytes in each `_tensor.py`; the other thirteen files in each client stay identical to their immediate parent.

The native representations cover complex32 and `float8_e4m3fn`, `float8_e4m3fnuz`, `float8_e5m2`, and `float8_e5m2fnuz`. Scalar decoding runs through the native scalar protocol. The frozen standalone FP8 HIA pack/unpack checks, their original negative controls, and the complete typed checks are retained with their original scope.

## Actual behavior on this image

| Original population | Canonical client | Matching client |
| --- | --- | --- |
| Fill and dtype matrix | 680/680 | 680/680 |
| Half-precision boundaries | 444/444 | 444/444 |
| Signed-integer boundaries | 1,464/1,464 | 1,464/1,464 |
| Scalar protocol observations | 6,714/6,714 | 6,714/6,714 |

The final six fill/boundary executions contain 5,176 comparisons. Their original numeric and error checks, wire streams, ownership observations, and clean native termination records are preserved. Before the item fix, each scalar protocol run matched 2,359 observations; the two final clients match all 6,714 while retaining the original tables, tensor inputs, and raw inputs.

The same `0387ac47…` image passes the complete original 3,918 comparisons in nineteen groups. The package binds those results to all 110 effective source/client files and retains all 31 actual job records, original comparison predicates and budgets, complete controller inverses, and saved failure records.

The archive includes 32,190 fixed-reference conversion observations across 7,724 boundary inputs for the subsequent public `Tensor.to` implementation. Those observations remain reference-only in this increment. Later `.to()` images and their native comparisons are separate work. This package does not add a new SOURCE admission or close a complete PyTorch subsystem contract.

## Reproduce the source and client assembly

Use CPython 3.12 or newer with assertions enabled. From a checkout of this commit, use fresh output directories:

```sh
python3 -I -S -B tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py \
  --output build/current96-source

python3 -I -S -B tools/current_runtime/ordinary_current96_storage_dtypes_r46_v1/apply.py \
  --base-assembly build/current96-source \
  --output build/current96-storage

python3 -I -S -B tools/current_runtime/ordinary_current96_signed_scalar_r46_v1/apply.py \
  --base-assembly build/current96-storage \
  --output build/current96-signed-scalar

python3 -I -S -B tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1/apply.py \
  --base-assembly build/current96-signed-scalar \
  --output build/current96-mish

python3 -I -S -B tools/current_runtime/ordinary_current96_complex32_float8_r46_v1/apply.py \
  --base-assembly build/current96-mish \
  --output build/current96-complex32-float8
```

The final command reconstructs `source82/`, `client14/`, and `canonical-client14/` and writes their complete identities to `ASSEMBLED_FILES.json`. Its declared maximum is 1,200 seconds and 4 GiB. The original cold compiler/linker runs and native behavior remain recorded executions: this offline command restores their complete bytes and replays their finite checks.

The entry checks exact input and output membership, all source/client forward and reverse transformations, typed units and the original DAG, complete ELF objects and stack analysis, full linker input and native image, original process authorities, and complete recorded comparisons. It performs no new compiler, linker, native, or Torch execution.

`ORIGINAL_RECORD_PATH_INDEX.json` preserves all 44,177 historical paths and their content identities. The output restores 29,321 distinct complete records, totaling 1,095,980,293 bytes. The package uses 2,763 physical files totaling 129,041,680 bytes; each archive part is at most 48,000 bytes and all complete decoded records retain their original hashes.

## Actual public entry and independent readback

The root execution of the exact declared public command completed with exit code 0 and empty stderr. Its complete output report has 407,839 bytes and SHA-256 `a3b61b8de55367ac12edc507985e54e5e230e00de1a5e846782d9e502837a155`.

An independent root check then reread all 110 assembled source/client files, all 2,763 package files, and all 29,321 restored records. It checked both SHA-256 identities and every canonical Git blob identity, rebuilt the namespace tree, reran the original source checker, and explicitly checked the archive's logical-byte total. The independent report has 47,173 bytes and SHA-256 `4aeb5f85dc59157b4af6d9b385572a6d6a4e6d85f291d423ae6a6013b08bb484`.

The [assembly execution record](../validation/current96-complex32-float8-r46/ASSEMBLY.json) retains the declared command, actual process authority and status, complete output identities, and independent review. The [CI workflow](../.github/workflows/current96-complex32-float8-r46.yml) reconstructs the same five-stage chain with each stage's original resource limits and verifies the exact final native identity and recorded populations. CI execution status remains separately observable in GitHub Actions.

The [complete acceptance ledger](../compatibility/full-acceptance.json) retains the original 17 full subsystem contracts and their existing qualification requirements.
