# Corrected layout on the existing dual autograd engine

This package constructs a new **2182-function HIA candidate** from the complete dual-roll2174 source. It incorporates the two already published actual-reference layout corrections while preserving the existing mixed-family and shared-leaf policies.

The package is source implementation and an executable CI route. **No successful execution is asserted by adding these files.** A source admission report is not a native build result; a native build result is not a numerical qualification. Use the new workflow's complete original evidence to establish those results.

## Native changes

Only two existing function bodies change:

- `rankn_repeat226_shape` becomes the exact published `repeat_empty_guard_v1` helper. This corrects the empty-tensor signed SymInt boundary.
- `command` becomes the exact published corrected roll router.

Eight functions are appended: the complete previous dual-roll dispatcher under `rankn_roll_actual228_previous_command`, plus the seven exact published `rankn_roll_actual228_*` correction bodies. These reject invalid supplied shift values before allocation and preserve actual flatten-roll independent-root semantics and temporary-root reclamation. All nineteen original roll numerical kernels remain byte identical.

The current dual AD implementation remains intact. Its existing opcode217/218 and opcode220/221 engines can coexist in one Owner under their explicit finite and IEEE domain policies. This candidate does not add the isolated branch's family selector and does not claim arbitrary cross-family graph compatibility.

## Complete source admission

`compose.py` requires these entire source identities:

| Input | Functions | SHA-256 |
| --- | ---: | --- |
| Dual roll parent | 2174 | `4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac` |
| Dual engine | 2154 | `96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9` |
| Common unfold parent | 2102 | `ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae` |
| Original roll donor | 2122 | `fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516` |

It first reproduces the entire original2174 from the exact2154/2102/2122 parents. It then invokes the unmodified published repeat and roll composers, verifies their complete source identities, and proves three independent whole-source inverses:

1. Original dual-roll2174.
2. Published repeat-corrected2174 (`34ed706154b41332920a7aab3954879df23f3e0730ef444e2b3c63ae04d9e08e`).
3. Published corrected-roll2130 (`09479e950ff60cebad1c67f2ce99a56de758aa33877f110bf7ba2e2d8fa196a6`).

The corrected2130 inverse explicitly accounts for the inherited dual shared policies and the independent repeat fix. All2182 bodies undergo SSA, branch and call-arity checks. Every captured input is read back completely before the source-only admission is emitted.

~~~sh
python3.12 -I -S -B tools/current_runtime/dual_roll_actual_v1/compose.py \
  --parent /absolute/parent2174.hepta \
  --dual /absolute/dual2154.hepta \
  --common /absolute/unfold2102.hepta \
  --roll /absolute/roll2122.hepta \
  --output /absolute/new-composition
~~~

## Two complete cold builds

`build.py` reconstructs2019 and2077, reconstructs the separate2071 IEEE donor, and executes the2088/2096/2102/2154/2122/2174 source chain. It then invokes the new composer and independently partitions, compiles and links the complete corrected image twice.

No ancestor object or ELF is reused. The required compiler SHA-256 is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the independently locked image16 linker is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.

~~~sh
python3.12 -I -S -B tools/current_runtime/dual_roll_actual_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --node /absolute/node \
  --output /absolute/new-application
~~~

Optional `--source2019` and `--source2077` inputs must match the entire fixed source identities. `--original1572` supplies the exact historical generator input instead of recovering it from the fixed historical commit. The builder captures whole child reports and all reported absolute complete input identities. It explicitly does not claim that it independently discovered every transitive constructor dependency.

Outputs include the complete source chain, stage process receipts and original streams, `composed/aggregate.hepta`, `composed/source-admission.json`, `native/`, `cold2/native/`, and `candidate.json`. A successful candidate receipt has status `PASS_DUAL_ROLL_ACTUAL_NATIVE_BUILD_ONLY` and records `native_application_executed=false`.

The independent artifact reader and all numerical gates are in [tests/dual_roll_actual_v1](../../../tests/dual_roll_actual_v1/README.md). The dedicated [workflow](../../../.github/workflows/hia-dual-roll-actual.yml) runs on both `main` and `hia/continuation-20261215`, with a manual dispatch entry point. It pins the upstream HIA checkout and action revisions, verifies two full cold builds, and executes the complete declared populations on one actual resulting image.

## Remaining boundary

Successful CI closes the correction-composition and same-image regression gap for these published populations. It does not establish general autograd, all dtype/device combinations, arbitrary graphs, all PyTorch APIs, the later isolated training branches, or full PyTorch rewrite completion. The new reports keep those claims false.
