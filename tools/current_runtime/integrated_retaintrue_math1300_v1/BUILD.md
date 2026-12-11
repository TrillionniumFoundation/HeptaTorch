# Build the integrated 1,300-function HIA candidate from a relocated checkout

The portable build and partition entry points resolve repository files from their own location. They retain the original source parser, ABI, object, linker, stack and input-identity checks. The candidate is the complete `aggregate.hepta` beside these scripts, SHA256 `3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79`.

## Required tools

Use Python 3 with assertions enabled and the fixed Linux x86-64 HIA compiler and linker. The builder verifies complete tool bytes:

| Tool | Required SHA256 |
| --- | --- |
| stack-module-compiler | b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f |
| stack-linker-session | 761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e |

Supply these binaries separately. This increment does not distribute or rebuild them. The builder does not import PyTorch. The resulting image is Linux x86-64; it is not a GPU or cross-platform backend.

## Reproduce the recorded candidate

Run from the repository root. Substitute three absolute paths below. Both output subdirectories must be new; existing directories are refused.

```bash
heptatorch_compiler=/absolute/path/to/stack-module-compiler
heptatorch_linker=/absolute/path/to/stack-linker-session
heptatorch_output=/absolute/path/to/new-heptatorch-output

python3 -I -S -B tools/current_runtime/integrated_retaintrue_math1300_v1/partition_portable.py \
  --runtime tools/current_runtime/integrated_retaintrue_math1300_v1/aggregate.hepta \
  --name targeted-retaintrue-math1300-original-partition-compiler-only \
  --prefix targeted_retaintrue1300 \
  --expected-build evidence/integrated-retaintrue-math1300-code-native-20261211/actual-extra/native-build-v1/cold/build.json \
  --output "$heptatorch_output/source"

python3 -I -S -B tools/current_runtime/integrated_retaintrue_math1300_v1/build_portable.py \
  --manifest "$heptatorch_output/source/manifest.json" \
  --source-root "$heptatorch_output/source" \
  --compiler "$heptatorch_compiler" \
  --linker "$heptatorch_linker" \
  --output "$heptatorch_output/native"
```

The expected-build option binds all 26 original unit-source and object hashes and the complete expected image. The successful image has 5,623,808 bytes and SHA256 `1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a`. Its report is `native/build.json`.

## Actual validation and limits

A new minimal directory containing the complete HIA source, Owner/RNG support, fixed stack inspector and supplied tool snapshots ran both commands successfully. All 26 freshly compiled objects and the linked image equal the original byte for byte. The original compiler/linker child limit remains 120 seconds, and all original source/object/link/stack limits remain in force.

The Python launcher rejected two intentional reads of the old source directory. All declared build inputs belonged to the new directory. This is a Python file-open audit; native operating-system calls were not traced.

A separate second cold build also compiled all 26 objects and linked the same image with distinct output file identities. Build reproduction does not execute Tensor operations or establish complete PyTorch API compatibility. Mathematical and targeted-gradient suites retain their own source/image bindings.

Complete controllers, reports, actual process authority, comparisons, input identities and the initial launcher-string failure are in [build evidence](../../../evidence/final1300-portable-build-and-second-cold-20261211/README.md). Original frozen qualification inputs remain available.
