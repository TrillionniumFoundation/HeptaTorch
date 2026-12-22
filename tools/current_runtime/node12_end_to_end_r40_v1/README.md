# Complete Node12 source, cold build, and native qualification

This entry reconstructs the published 3,935-function source basis through the integration3941, query5, query6, and Node12 layers, then builds all 41 native compilation units and links the HIA image. It also reconstructs the complete 13-module frontend, runs the existing 97 decoder controls, and executes the original 12-case native qualification against two frozen Torch captures. Every numerical observation comes from the freshly compiled image.

## Run

From a checkout containing the pinned resource namespaces, provide an independent copy of the exact 3,935-function source basis and the two pinned HIA compiler tools. Paths must be absolute, contain no symlink components, and output must be absent. Supply the full SHA-256 of this directory's INPUTS.json explicitly:

```sh
/usr/bin/python3 -I -S -B /absolute/repository/tools/current_runtime/node12_end_to_end_r40_v1/run.py \
  --repository /absolute/repository \
  --basis /absolute/basis \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --inputs-sha256 INPUTS_JSON_SHA256 \
  --output /absolute/new-output
```

The basis uses `tools/current_runtime/source/runtime.hepta`, its complete manifest, and all 40 listed source units. INPUTS.json pins the full basis, tool binaries, 133 repository resources, frontend bridge, original controller, cold-plan adaptation, and every expected native product. No compiler executable or saved native object is downloaded or inferred.

## Accepted execution

`report.json` is written with `PASS_SOURCE_COLD_AND_NATIVE12` only after all source transitions, complete forward/inverse frontend bridge, decoder population, 41 native compilers, linker, ELF relocation audit, native semantic population, saved-wire replay, and lifetime checks pass. The original 12-case controller and its observations remain byte-identical to their published parents. The cold controller has four exact contract and schema edits, with its whole inverse checked before any output directory is created.

`explicit-products.json` identifies the new image, runtime, manifest, build manifest, cold report, frontend directory, and frontend index for additional independent native qualification. This binding is emitted after the entire cold build succeeds. It remains a cold-build binding if a later native check fails; the end-to-end report alone establishes full entry success.

The entry retains each actual invocation, terminal receipt, complete stdout and stderr, all accepted tree members, and full-byte plus nine-field filesystem observations. There is no automatic retry or reuse of saved native objects. A failed phase leaves `failure.json` and its completed evidence in the selected output directory. A subsequent corrected run requires a new output directory.

## Scope

The fixed target contains 3,941 core functions, 40,489 blocks, 182,115 instructions, 41 units, and 32,768 external source and ELF call relocations. The existing 14 resource limits are unchanged and external relocation headroom is zero. This entry performs no Torch execution or network request: the two Torch reference captures are frozen inputs. Original 2,130-case compatibility coverage and additional node controls are separate qualifications and must bind to this entry's new products explicitly.

All 17 full PyTorch rewrite gates remain HOLD. Passing this entry does not promote production defaults or claim complete PyTorch coverage. It makes the published source-to-native path reproducible from one command and supplies exact fresh artifacts for subsequent implementation work.
