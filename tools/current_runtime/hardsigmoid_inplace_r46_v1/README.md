# Native in-place Hardsigmoid, F32 and F64

This component implements `functional.hardsigmoid(input, inplace=True)` and `nn.Hardsigmoid(inplace=True)` through native HIA code. The fixed public API qualification covers Float32 and Float64, ranks 0 through 4, owned tensors and supported views, tracked and untracked execution, shared versions, Saved lifetime, and rejection side effects.

The qualified image is **16,101,376 bytes**, SHA-256 `4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747`. Its source contains **4,211 functions in 52 units**, 70 source files, 14 client files, and 22,154 external ELF relocations. A real cold build executes all 52 compilers and one linker. Every original toolchain limit remains fixed.

## Implementation and source proof

The successor starts from the published `f64_normalization_saved_messages_r46_v1` source6 parent. It changes 15 complete existing HIA functions and adds 16 helpers. Seven complete client text transformations dispatch the operation, expose native gradient node names, preserve Saved diagnostics, and implement the module representation. Tensor values and gradients are computed by HIA.

The new public operation is 64160, internal gradient kind 64, and public gradient node codes 22 (`HardsigmoidBackward0`) and 23 (`CopySlices`). The native implementation captures the pre-mutation values and routes the saved derivative through the existing graph engines. It preserves the Float64 derivative constant observed in the pinned Torch CPU implementation, including the Float32 reciprocal promoted to Float64. The fixed comparison checks every data and gradient word, including NaNs, infinities and signed zero.

The package contains complete before/after bodies, new bodies, unit prefix changes and client transformations in `transform/`. The unchanged source generator is in `source/GENERATE.py`. Reconstruction physically restores all 67 parent source files and all 14 parent client files, checks the full inverse, and verifies the reconstructed 70 source files and 14 client files against `CONTRACT.json`. Existing function ABIs, owners and all 14 limits are checked.

Private final proof: 308,262 bytes, SHA-256 `a1ba576beebfd977ac743924f5bf742011ab8544c044e22287197edecc4e8c88`. The public proof has different path metadata and reconstructs exactly the same source and client bytes.

## Actual qualification

The original fixed 208 cases passed both on the development cold image and through the public reconstruction/build/run entry points. Each execution includes **208 complete Owner audits and 208 fresh full wire replays**. The population is 160 dtype/API/layout/gradient-mode cases, 32 IEEE cases and 16 Saved cases.

The following original compatibility groups were actually executed on the same exact image. Their original inputs, workers, predicates and CPU profiles are retained.

| Group | Result |
| --- | ---: |
| Original F32 and ordinary F32 | 221 + 112 / 333 |
| F32 normalization | 494 / 494 |
| F64 normalization | 494 + 228 / 722 |
| Complex fresh reference pair | 2 / 2 |
| Complex original matrix | 35 / 35 |
| Complex global sum | 56 / 56 |
| F64 training and checkpoint recovery | 8 / 8 |
| Training composition | 52 / 52 |
| Saved/Copy controls, including original opcode 57 rollback | 204 / 204 |
| Saved message controls | 42 / 42 |
| F64 selection / Owner / protocol / regression | 234 + 16 + 16 + 72 / 338 |
| Broad original numerical and protocol controls | 2130 + 14 |
| Held view gradient-node identity | 16 / 16 |
| Copy and gradient-node controls | 36 / 36 |

The public executable runs the fixed208 suite. The complete actual compatibility results and their original executable controllers are preserved in the evidence archives. Compatibility groups were executed on the development image with the same bytes as the independently cold-built public image; this package does not label those groups as separately executed by the public208 entry.

The primary fixed208 reference is the recorded Torch 2.15.0 CPU build at git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, Python 3.12.16, AVX512, one thread. Compatibility groups retain their own original profiles, including AVX2 where originally fixed. Native execution imports neither Torch nor NumPy.

## Reconstruct, build and run

Use the complete public source6 dependency produced by `tools/current_runtime/f64_normalization_saved_messages_r46_v1/reconstruct.py`, following that package's dependency instructions. Its output `REPORT.json` must have status `PASS_PUBLIC_SOURCE67_PARENT67_INVERSE`. Pass that output directory as `--parent` below.

The fixed native Python executable has SHA-256 `52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41`. The Linux native compiler and linker are supplied explicitly and checked against the exact pins in `CONTRACT.json`.

Set `hepta_package` to this package directory, `hepta_source6` to the reconstructed source6 output, and `hepta_compiler` / `hepta_linker` to the pinned tools. Each output directory must be new.

```sh
python3.14 -I -B -S "$hepta_package/reconstruct.py" \
  --parent "$hepta_source6" --output ./hardsigmoid-source \
  --source-inputs-sha256 441f750259386c32cf78cb8d25e20ad7d915515ecb3833573489464135838b12

python3.14 -I -B -S "$hepta_package/build.py" \
  --source ./hardsigmoid-source \
  --compiler "$hepta_compiler" --linker "$hepta_linker" \
  --output ./hardsigmoid-cold \
  --source-inputs-sha256 441f750259386c32cf78cb8d25e20ad7d915515ecb3833573489464135838b12

python3.14 -I -B -S "$hepta_package/run.py" \
  --source ./hardsigmoid-source --cold ./hardsigmoid-cold \
  --output ./hardsigmoid-fixed208 \
  --source-inputs-sha256 441f750259386c32cf78cb8d25e20ad7d915515ecb3833573489464135838b12
```

`SOURCE_INPUTS.json` fixes the source and test entry files. `INPUTS.json` inventories the complete final package. The entry points also accept `--inputs-sha256` with that full manifest's digest.

The public reconstruction preserves the unchanged generator's dependency order `emit.py`, `basegenerate.py`, `generate.py` when serializing its input. The first public attempt used sorted JSON transport and failed during module loading before producing a candidate; its full failure, input and output remain archived.

## Restore the complete evidence

The `complete` archive contains 102,899 original development and structure evidence files (1,966,776,159 bytes). The `public` archive contains 5,771 files from the public reconstruction, cold build, fixed208 execution and their failure history (213,102,862 bytes). Identical byte contents are stored once; restoration creates independent regular files, checks every byte, mode and path, and records all nine physical fields again. Archive manifests retain all original physical fields.

```sh
python3.14 -I -B -S "$hepta_package/restore.py" \
  --archive complete \
  --archive-index-sha256 dd3b3bd36a46b80c6a43c2861c6dd0e1d4321ee927ef4d9c9e62973540f7d47f \
  --output ./hardsigmoid-complete-evidence

python3.14 -I -B -S "$hepta_package/restore.py" \
  --archive public \
  --archive-index-sha256 99e4e50b1fad6e7e46094932539e691f5c356aea833b058a44ced7c449f5f458 \
  --output ./hardsigmoid-public-evidence
```

Original paths inside reports remain provenance. Restored files appear under `restored/numeric`, `restored/structure`, or `restored/public`; the archive manifest gives the original roots. Full reference data, all original wire frames, owner tables, process streams, source inverses, cold products, and the 0/208 baseline, 95/208 first implementation, and every subsequent failed stage are preserved.

## Scope

This is the independently qualified Hardsigmoid component. The source6 Saved24 six alias-creation failures remain outside its closed scope. Full original35 qualification, LayerNorm, normalization casts, root's combined-client joint160, and a complete PyTorch rewrite are not claimed. The stopped geometry/VM-domain work was not resumed. Git references are written only by the publishing root agent.
