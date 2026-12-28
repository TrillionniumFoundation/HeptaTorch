# Complex retained gradients: executable HIA increment

This increment composes with the exact 110-file `fb1b2ab3` alpha-capacity assembly. It applies HIA function bodies to the aggregate runtime and each real compilation unit, updates the manifest, and validates all 64 units with the original builder. It does not modify the frozen source packages or a default build configuration.

The `--alias` candidate changes 11 runtime functions and two copies of the Python client's `Tensor.to` dispatch. Tensor conversion, backward, storage, versions and gradient arithmetic all execute in HIA. The test oracle is a separate installed PyTorch process.

## Implemented behavior

The original retained-gradient proposal supplies the `retained_enable`, `normalization_cast_assign_r46_v1` and `normalization_cast_add_into_r46_v1` bodies. The executable increment also makes the corresponding low-rank forward calls reachable, allows `grad = None` only after validating the supported cast graph, and applies the existing real-component gradient layout decision to F32/F64.

The alias path uses the existing storage and version ownership machinery. Internal copy mode 2 keeps the storage of an explicit same-type complex seed. Mode 3 preserves same-type complex gradients or, for a single element, projects the matching real component through a storage alias. Other conversions allocate and convert through the existing kernel. Ordinary internal copy modes 0 and 1 retain their previous meaning.

The backward loop carries the original public seed storage identity. A complex leaf whose incoming gradient still shares that storage receives an independent gradient copy and the corresponding version change. A conversion that has allocated new storage can be adopted when its layout is suitable. Adoption is limited to private gradients; public temporary gradients retain the original clone-and-retire behavior. Retained nonleaf gradients always own independent data, and accumulation publishes a new retained-gradient object.

## Verified numerical candidate

The v5 candidate has 4,455 functions, 44,247 blocks and 210,677 instructions in 64 units. Its full function ABI, all 14 original limits, the complete module DAG, all unchanged function bodies and complete SSA declarations passed the original source checks.

A fresh build compiled all 64 units and linked with the exact restored tools. Its ELF is 16,723,968 bytes with SHA-256 `ced64d04b93ef5fbdb21ff623fb2ab3850076e433542059f9c4ef2d7c693cdf4`. The local process boundary was 600 seconds and 4 GiB address space; this is not an original systemd/cgroup qualification.

The unchanged numerical controller, SHA-256 `9d20b58e763487d6aac34410f436a5f607a166fe19c4a809f4f80fa49a9fe979`, passed 160/160 against PyTorch 2.10.0+cpu (`449b1768410104d3ed79d3bcfe4ba1d65c7f22c0`). It checks all four F32/F64/C64/C128 source types, two complex targets, ranks 0–4, direct and opposite-type two-cast chains, accumulation and clearing, exact dyadic values, held gradient identity/lifetime, version changes and final seed observations.

## Verified live-owner composition

The numerical controller audits after its exercise function returns. At that point Python graph references have been released. Independent stage-by-stage testing found that a live real-to-complex cast graph is rejected by Owner audit before backward. The numerical 160 pass therefore does not qualify live graph ownership or external gradient mutation.

The separate `gradient_copy_r50/apply.py` integration admits C64/C128 cast nodes to the existing strict native cast audit helper. It preserves the full graph validator and all storage, reference and copy admission checks. Its six added instructions compose with v5 without changing any of the 11 numerical functions.

That combined source passed a fresh 64-unit build. The 16,723,968-byte ELF has SHA-256 `5e43b650a68cebf9402f93bcd9988f4a1e74ba0803631447044ed0a4c9fde0cc`. The following independent controllers all passed exact comparison to their corresponding PyTorch observations on that same ELF:

| Controller | Cases | Live Owner audits | Coverage |
| --- | ---: | ---: | --- |
| `run.py` | 160/160 | 0 | Original numerical and final-release observations |
| `run_live.py` | 160/160 | 1,120 | Original assertions plus audits while casts, gradients and graph nodes remain alive |
| `alias_live.py` | 40/40 | 200 | Leaf-gradient mutation, second backward, seed release and retained-gradient independence |
| `real_live.py` | 24/24 | 108 | F32/F64 cross-casts, explicit/implicit seeds and public temporary retirement |

These 1,428 successful live checks cover the earlier graph-lifetime blind spot. The companion Owner integration also records its own 53 mutation and rejection-guard cases. These are bounded tests of this composition; the original 318, original 224 and larger regressions remain separate populations, with no transferred pass counts or whole-wire qualification.

## Reproduce the source and numerical checks

```sh
python3 -I -S -B tools/current_runtime/complex_retained_native_r50/apply.py \
  --base-assembly /absolute/fb1b/candidate \
  --output /absolute/fresh-complex-candidate --alias

python3 -I -S -B /absolute/fresh-complex-candidate/source82/tools/current_runtime/build.py \
  --manifest /absolute/fresh-complex-candidate/source82/tools/current_runtime/source/manifest.json \
  --source-root /absolute/fresh-complex-candidate/source82/tools/current_runtime/source \
  --compiler /absolute/exact-tools/stack-module-compiler \
  --linker /absolute/exact-tools/stack-linker-session \
  --output /absolute/fresh-native-build

/absolute/torch-python -I -B tests/complex_retained_native_r50/run.py \
  --engine torch --output /absolute/fresh-reference

python3 -I -S -B tests/complex_retained_native_r50/run.py \
  --engine native --client /absolute/fresh-complex-candidate/client14 \
  --binary /absolute/fresh-native-build/heptatorch \
  --output /absolute/fresh-native-tests --compare /absolute/fresh-reference/RESULT.json
```

Every output directory must be fresh. Run each test controller against PyTorch and native with the same controller bytes. `apply.py` without `--alias` reproduces the earlier six-function comparison candidate; use `--alias` for the verified v5 numerical behavior.

For the live-owner composition, apply the companion integration before the cold build:

```sh
python3 -I -S -B tools/current_runtime/gradient_copy_r50/apply.py \
  --assembly /absolute/fresh-complex-candidate \
  --output /absolute/fresh-owner-candidate
```

Build from `fresh-owner-candidate`, then use its client and the resulting image with each of `run.py`, `run_live.py`, `alias_live.py` and `real_live.py`. Generate a separate PyTorch reference with the same controller before each native comparison. The three added controllers preserve the original numerical controller byte-for-byte.
