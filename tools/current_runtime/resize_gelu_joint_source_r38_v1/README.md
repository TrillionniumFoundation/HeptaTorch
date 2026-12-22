# Rebuild the frozen SiLU / Resize / GELU source union

This namespace publishes the exact HIA source union and a visible copy of its qualified Python frontend. It retains the complete old/new function bodies, declaration prefixes, function order, unit manifests and inverse for each source layer. The source carrier contains 148 files / 1,656,793 bytes in a 122,220-byte xz archive. The fixed archive SHA-256 is `b34a626fe44a0a195a9f07390e1e2cea39f642dca58e5032385c1f04890b33fb`.

## Offline public reconstruction

Use Python 3.12 or later from a checkout containing the public scientific packet and these source entries. Each output directory must be new. Run from the repository root:

```sh
python3 -I -S -B tools/current_runtime/joint3892_developer_v1/materialize.py \
  --output /absolute/new/joint3892-development

python3 -I -S -B tools/current_runtime/joint_call_partition_r36_v1/apply.py \
  --parent /absolute/new/joint3892-development/source \
  --output /absolute/new/joint3892-partition

python3 -I -S -B tools/current_runtime/resize_gelu_joint_source_r38_v1/restore_source.py \
  --carrier tools/current_runtime/resize_gelu_joint_source_r38_v1/carrier-index.json \
  --base /absolute/new/joint3892-partition/candidate \
  --output /absolute/new/resize-gelu-source
```

The first entry reads the public `abs_softplus_logsigmoid_joint_v1` packet and supports its documented `--packet` or `--archive` inputs. The second reproduces the fixed 31-unit Joint partition. The last command validates the index Git object, all five carrier Git objects, compressed bytes and every archive member, then runs the original source materializer. All inputs are local; the three commands start no compiler, HIA runtime or Torch process.

The restored package is `/absolute/new/resize-gelu-source/package`. The final complete source checkout is `/absolute/new/resize-gelu-source/materialized/03-gelu-v3-union`. Full source inverses are retained under `materialized/inverse/`.

| Layer | Changed existing bodies | Added bodies | Functions | Units |
| --- | ---: | ---: | ---: | ---: |
| SiLU inplace / gradient mode | 10 | 10 | 3,857 | 32 |
| resize_ | 4 | 10 | 3,867 | 33 |
| ELU/CELU/GELU qualified arithmetic | 4 | 6 | 3,873 | 33 |

The parent runtime is 12,524,923 bytes / `d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc`. The final runtime is 12,635,139 bytes / `e36ea69905cc2aedbea672130118a29c9b7ddcc1e039c3ffde6b36932825a98e`; its manifest is 7,123 bytes / `959c02967856f2be3b0cff601f99429447f247e2f9fdd98a412b09a84abf8f77`. Reconstruction checks every complete source file and reconstructs each previous source tree byte for byte.

## Cold build

The restored `package/cold-reproduction.json` records the complete argument layout and compiler/linker identities. With those separately supplied qualified tools, run:

```sh
python3 -I -S -B /absolute/new/resize-gelu-source/materialized/03-gelu-v3-union/tools/current_runtime/build.py \
  --manifest /absolute/new/resize-gelu-source/materialized/03-gelu-v3-union/tools/current_runtime/source/manifest.json \
  --source-root /absolute/new/resize-gelu-source/materialized/03-gelu-v3-union/tools/current_runtime/source \
  --compiler /absolute/qualified/stack-module-compiler \
  --linker /absolute/qualified/stack-linker-session \
  --output /absolute/new/resize-gelu-cold
```

Compiler SHA-256: `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. Linker SHA-256: `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. The recorded image is 14,548,992 bytes / `9abd64d7b3026d67953fe240d115135f18edd8a14651041378c4ab9d8ad32cfa`. Two actual cold builds produced identical 33 objects, link request and image, with zero object reuse. All fourteen resource limits remain unchanged. The actual ELF undefined-symbol relocation count is 32,713 of 32,768, leaving 55 entries.

## Exact frontend boundary

`qualified_frontend/heptatorch/` is the complete fixed 13-module frontend used with that image. Its historical comparison base is the 12-module frontend at commit `556f56573f1c5e5cce032de99b023b146b35cd4c`, also preserved at `e83073dc531fe7d1bd4296c27dc5e1d9d721e4fa`. Five existing modules change, seven remain byte identical, and `_grad_mode.py` is explicitly added. The package includes all twelve main files, all twelve complete inverses, five patches and opcode inverse data. The full 62,081-byte main `nn.py`, including checkpoint hooks, extra state and recursive save/load, is preserved as the prefix of the 63,457-byte qualified `nn.py`; only the fixed 1,376-byte activation append follows it.

The historical twelve-module Hard, Mish/SELU and GELU inputs retain their original drivers and qualification. Explicit thirteen-module driver adaptations keep frozen cases, observer/comparer bytes, references and numeric policies unchanged. Their new native runs qualify this complete thirteen-module frontend separately.

The later `bc67d70037cef7285d9ed91f90e727d8d58b4362` F64 L1/scalar-broadcast VJP update is outside this fixed source union. It requires a separate merged candidate and joint qualification. These visible frontend copies must not overwrite that newer main frontend.

## Bounded evidence

The actual union run passed all 6,379 frozen observer cases: 2,944 ELU/CELU/GELU, 163 resize_, 1,376 SiLU inplace, 136 gradient-mode/Parameter/view, 1,008 Hard and 752 Mish/SELU cases. Those sessions contain 617,010 frames and 3,015,874 compared fields. All six saved observer replays and strict comparisons also passed.

An additional 4,272 original wire sessions (3,896 Joint plus 376 SiLU) reproduced every original request/response byte across 472,868 frames. Frozen checkpoint tests passed 41 control and 14 native cases; Module16 and SGD25 also passed. Their 56 complete native sessions, including the SGD peer process, contain 1,648 frames. Every native stream and terminal record was retained.

`qualification.json` fixes the products, populations and evidence identities. `evidence/` contains the saved-reader, exact source-chain, frontend and ELF receipts. `frozen-reader/` preserves the original 21,210-byte saved reader and its 60,289-byte config. That reader passed independently, checking both source/cold inverse layers, all six strict replays, original wire bytes, checkpoint framing and the full local scientific inventory.

The complete new scientific inventory is separately retained: 173,023 files / 4,080,018,568 bytes, manifest 119,103,690 bytes / `d8fc86b99fdf1e9306c395368d897f2eadbfa17a860d425e02d38a17d2600873`. This small source carrier does not include that entire inventory. Full saved-reader replay needs those exact files, through its original paths or the manifest-preserving `--restored-root` and `--manifest` options. Historical SiLU and Resize failures remain in that retained inventory and the original complete archives.

Resize163 used a fixed Torch prefix/version and bounded imported-file guards. It does not establish a fresh 12,567-file installed-tree gate. All seventeen full-contract gates remain HOLD/open. Default runtime, source33 and original35 are unchanged; the independent F64 no_grad-view0016 counterexample remains open. This package makes no claim of a complete PyTorch rewrite or a general address-safety proof.
