# Native F64 leaf matmul autograd

This source adds leaf-input F64 matmul differentiation to the frozen combined2806 runtime. It supports rank 1–4 vector, matrix and batch broadcasting within the existing low-rank descriptor model, shared leaf operands, retained output gradients, repeated backward with retained graph, clearing bindings while previously published gradients remain alive, and original saved-value/version lifetime checks. Other operand graphs and higher-rank autograd remain separate work.

The source is HIA. Python composes the unchanged parent and invokes the original native compiler/linker. Numerical execution occurs in the resulting ELF. The entire original parent is recovered by a checked inverse; all native call arities and the call graph are checked. There are 30 added functions and five changed originals, with 2,801 originals unchanged. These are source identities, not PyTorch coverage counts.

## Actual evidence

The current aggregate is 9,445,743 bytes, SHA-256 `348b899231295106284697e4c811a622ba96891332acaedd93ecd65dbad86f70`. Two independent cold builds produced the same 54 units and 169 complete products. The native ELF is SHA-256 `855c136b29fa5eea186c27da2d44c4a042612a9803a3d82fbcd40493e8385a3f`.

All 48 finite native cases passed, including 3,224 protocol frames and 6,448 complete Owner observations. The independent integer oracle checks exact numerical values and leaves the sign of zero unspecified. A separate comparison with the actual fixed PyTorch observations checks every bit, shape, stride, storage, version and public flag: all 7,350 compared fields agree. Full raw replay and the final custody join are pending at this checkpoint.

The preceding source's 66 signed-zero/version discrepancies and the intermediate compiler type error remain preserved. The correction uses native direct products, layout copying and in-place gradient merging; no observed metadata is patched in the host observer.

## Build

Use the complete frozen combined2806 aggregate and the original project/compiler/linker inputs recorded in `build-dependencies.json`:

```sh
python3 -I -S -B tools/current_runtime/f64_leaf_matmul_ad_v2/build.py \
  --project PATH_TO_PROJECT --parent PATH_TO_COMBINED2806_AGGREGATE \
  --compiler PATH_TO_STACK_MODULE_COMPILER \
  --linker-image16 PATH_TO_STACK_LINKER_SESSION --output NEW_OUTPUT_DIRECTORY
```

Both cold builds and every original product predicate execute. Qualification applies to this source and ELF only. Full PyTorch rewriting remains HOLD.
