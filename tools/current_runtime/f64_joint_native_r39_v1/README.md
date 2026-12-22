# Cold build of the 3,878-function source union

This entry reconstructs the public SiLU, `resize_`, GELU, and F64 scalar-broadcast source union, then compiles every unit and links the native image with the frozen HIA toolchain. It verifies the complete output against the first native build of the source partition published in `c46a2b15e71a5c464488fc09afdc97a4e9613296`.

| Product | Fixed result |
| --- | --- |
| Core function bodies | 3,878 |
| Compilation units | 34 |
| Fresh native tool processes | 34 compilers and 1 linker |
| Native image bytes | 14,565,376 |
| Actual ELF external relocations | 32,643 |
| Remaining external-call slots | 125 of the original 32,768 |
| Compiler/linker resource limits | All 14 unchanged |

The complete native image SHA256 is `310f6d8e9404f81e53caf2fe49048891b945c9b561c5cc253a94877ec5de4968`. The runtime source SHA256 is `0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581`; the manifest SHA256 is `19f9fc4888ad300c572d15a60f874ff5250cacfa8087dbe1fe31563d47420f6f`.

## Rebuild

Run the entry from a checkout containing the public source packages. Supply the original verified archive accepted by `joint3892_developer_v1/materialize.py`; that materializer selects the frozen sources, builder, inspector, compiler, and linker without expanding the complete scientific history.

```sh
python3 -I -S -B tools/current_runtime/f64_joint_native_r39_v1/build.py \
  --archive /absolute/path/scientific-atoms.tar.xz \
  --output /absolute/path/new-r39-build
```

The output directory must be absent. The scripts use the Python standard library and the extracted native HIA compiler and linker on Linux x86-64. The numerical qualification suites have their separately frozen Python and Torch profiles; a cold build does not import Torch or run the produced runtime.

`--packet` can select the original packet directory instead of an archive. The `--materializer`, `--partition`, `--union-source`, and `--f64-partition` options allow the same pinned inputs to live in different directories. Their default locations are the corresponding sibling packages under `tools/current_runtime/`. Every indexed file is verified before use and checked again after the build. For `--materializer`, both the supplied and resolved file names must be `materialize.py`; the entry executes the canonical path already present in the verified input index. A different basename is refused before any child process starts.

## Source chain

The public entry performs these steps in order:

1. `joint3892_developer_v1/materialize.py` restores the exact 3,847-function frozen basis and native toolchain.
2. `joint_call_partition_r36_v1/apply.py` applies the published 62 whole-function moves while preserving all function bodies.
3. `resize_gelu_joint_source_r38_v1/restore_source.py` restores the three exact layers published in `1e31dc467546407ada3a00dee8703d4dab8fafa9`: SiLU/grad-mode, resize, and GELU. The resulting source has 3,873 functions in 33 units.
4. `f64_joint_partition_r39_v1/apply.py` applies the existing F64 scalar-broadcast correction and five helpers, then reconstructs the published 34-unit assignment. This step verifies the whole runtime and original-unit inverses. It does not rerun a placement search.
5. The unchanged builder compiles all 34 units from source and invokes the unchanged linker. It checks complete function bodies, the original 14 limits, input identities, stack requirements, and the absence of reused objects.
6. `inspect_relocations.py` reads every complete object and counts relocations to undefined ELF symbols. The entry compares all 34 object hashes and sizes, the complete ELF hash and size, source identities, resource limits, and stack results against `expected-products.json`.

`INPUTS.json` pins 30 upstream package files, the materializer, and the three executable/expected-product files in this directory. The upstream commit and Git blob identities are recorded where those files were retrieved through GitHub. The original scientific archive is independently checked by the materializer's frozen extraction contract.

## Outputs and evidence

The result is `OUTPUT/cold/heptatorch`. Its full build record is `OUTPUT/cold/build.json`; the exact source and manifest are beside it. `OUTPUT/joint/` is a complete source checkout. `OUTPUT/report.json` records the public entry result, and each phase retains its exact request, stdout, stderr, terminal state, and elapsed time. Failure leaves those records available for diagnosis.

The first source restoration, complete native build, and actual ELF census are preserved under `validation/first-*`. They establish the expected products independently of this wrapper. A separate run of the public entry starts with an empty output directory and checks all complete products against those fixed values; its compact receipts are retained under `validation/public-entry/`. Review then identified and repaired a materializer argument binding gap. The original v1 entry files remain in `validation/entry-v1/`; the repaired entry's complete cold replay and refusal of an unindexed basename are preserved under `validation/public-entry-v2/`. The latter control creates only its diagnostic report and starts no materializer, compiler, or linker process.

Runtime numerical, alias, version, and lifetime qualification remains distinct from cold-build identity. This package preserves the published source bodies and creates a reproducible native product; it does not change the default runtime or certify additional frontend behavior. The 17 full PyTorch contract gates remain HOLD/open.
