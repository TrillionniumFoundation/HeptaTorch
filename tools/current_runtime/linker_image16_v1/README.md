# Native application image capacity: 16 MiB

This is a separate native linker profile. It increases the application image
bound from 8 MiB to 16 MiB while retaining a 32 MiB link-request bound, 64 object
limit, original object/module/ABI checks, and the 8 MiB application stack budget.
It does not qualify the complete runtime or the complete PyTorch rewrite.

The actual 2154-function application is 8,245,248 bytes. The fixed capacity
fixture appends 64 genuine HIA functions with 768 constant instructions each,
retains every original parent byte, and compiles all 2218 functions in 55 units.
Its resulting ELF is 9,084,928 bytes: above the old image limit and below the new
one. The fixture never increases an ELF section or object length in metadata to
pretend that more source was compiled.

## Source and native identity

`source.py` starts from the complete pinned 44-function entropy-linker source.
It changes nine integer constants in exactly three functions, proves the entire
original source byte inverse and preserves the other 41 functions unchanged.
The relocation bitmap moves from the lower workspace to `[16 MiB, 32 MiB)`.
All three bitmap-base references move together, so the expanded bitmap cannot
overlap the inherited module and stack metadata below 16 MiB.

`build.py` derives the complete fixed input32 builder
`ca2cf0082d1359c74c55eae45a26e1207623e65c6c218d6cbbe393dac7c02387`.
The original bootstrap prefix is still reproduced with its original **16 MiB**
workspace. The new native filter receives **32 MiB** workspace and **32 MiB**
input. Only bootstrap headers change; application startup stays unchanged.
All native compiler/linker calls, raw streams and original input checks remain
active. An explicit `--discovery` mode produces an unpinned development receipt
and cannot satisfy the cold-build admission.

The separately reproduced native tool is:

```text
generator-session-linker-image16
450560 bytes
SHA256 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68
```

It is not assigned the original input32 linker SHA.
`native-lock.json` fixes its content identity. Qualification additionally requires
two current cold builds, their complete comparison, and the application controls.
`cold_pair.py` reads both complete builds, all four actual process streams per
build, and every input snapshot. The final reader verifies the exact authoritative
415-input population: the original 412 upstream/bootstrap inputs plus this
builder, the source derivation and the new content lock. The two cold builds
have 440 independently owned files compared byte for byte.

## Reproduce

The following commands assume the pinned Hepta checkout and source-built
`build/fresh-pinned-toolchain/hepta-stack-budget` already exist. The checkout must
be exactly `f33d8da316de8fdf27b504371f1a5310997ff548`; the builder verifies it and
all pinned upstream source inputs. Every output directory must be new.

```bash
python3 -I -S -B tools/current_runtime/linker_image16_v1/build.py \
  --upstream build/pinned-hepta-upstream \
  --stack-build build/fresh-pinned-toolchain/hepta-stack-budget \
  --output build/linker-image16-cold1-v1
python3 -I -S -B tools/current_runtime/linker_image16_v1/build.py \
  --upstream build/pinned-hepta-upstream \
  --stack-build build/fresh-pinned-toolchain/hepta-stack-budget \
  --output build/linker-image16-cold2-v1
python3 -I -S -B tools/current_runtime/linker_image16_v1/cold_pair.py \
  --first build/linker-image16-cold1-v1 --second build/linker-image16-cold2-v1 \
  --output build/linker-image16-cold-pair-v1.json
python3 -I -S -B tools/current_runtime/linker_image16_v1/padding.py \
  --parent build/dual-autograd2154-v1/native/runtime.hepta \
  --output build/linker-image16-capacity-v1/composed
python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime build/linker-image16-capacity-v1/composed/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name image16-valid-padding-over2154-v1 --prefix hiaimage16pad \
  --output build/linker-image16-capacity-v1/source
python3 -I -S -B tools/current_runtime/linker_image16_v1/portable.py \
  --manifest build/linker-image16-capacity-v1/source/manifest.json \
  --source-root build/linker-image16-capacity-v1/source \
  --compiler build/fresh-pinned-toolchain/hepta-stack-budget/native/stack-module-compiler \
  --linker build/linker-image16-cold2-v1/generator-session-linker-image16 \
  --output build/linker-image16-capacity-v1/native
python3 -I -S -B tools/current_runtime/linker_image16_v1/controls.py \
  --parent-build build/dual-autograd2154-v1/native \
  --padded-build build/linker-image16-capacity-v1/native \
  --old-linker build/fresh-pinned-linker32/generator-session-linker32 \
  --new-linker build/linker-image16-cold2-v1/generator-session-linker-image16 \
  --output build/linker-image16-controls-v1
python3 -I -S -B tools/current_runtime/linker_image16_v1/controls.py \
  --parent-build build/dual-autograd2154-v1/native \
  --padded-build build/linker-image16-capacity-v1/native \
  --old-linker build/fresh-pinned-linker32/generator-session-linker32 \
  --new-linker build/linker-image16-cold2-v1/generator-session-linker-image16 \
  --output build/linker-image16-controls-v1 --replay
python3 -I -S -B tests/rankn_expand_v1/integration_repeat.py \
  --runtime build/linker-image16-capacity-v1/native/heptatorch \
  --output build/linker-image16-application-integration-v1
python3 -I -S -B tools/current_runtime/linker_image16_v1/final.py \
  --first build/linker-image16-cold1-v1 --second build/linker-image16-cold2-v1 \
  --cold-pair build/linker-image16-cold-pair-v1.json \
  --controls build/linker-image16-controls-v1 \
  --integration build/linker-image16-application-integration-v1 \
  --output build/linker-image16-capacity-admission-v1.json
```

`portable.py` is an independently scoped adapter of the complete original
portable builder. Its whole source inverse changes the linker pin, declares the
16 MiB image bound, tightens the old outer output-length check to that bound, and
records the adapter/lock inputs. Compiler, per-object source and instruction
limits, complete function coverage, signatures, module dependency checks, link
request limit and stack inspector remain unchanged.

## Actual validation scope

The control matrix contains 38 actual linker processes: three successful links
and 35 clean refusals. The unmodified 2154 request produces byte-identical original
ELFs with both linkers. The genuinely compiled larger request is refused by the
old image bound and accepted by the new tool. The original eleven protocol refusal
classes and invalid request lengths at 32 MiB minus one, exactly 32 MiB, and
32 MiB plus one remain checked. Three additional negative relocation controls
check duplicate patch starts and relocation intervals crossing or starting at
the target section end. These explicitly invalid metadata controls are separate
from the genuine-source positive capacity proof.

The pure replay re-reads every original request, stdout, stderr and process
receipt. The final gate also checks that all original input bodies and physical
identities match between actual execution and replay.

The actual larger ELF executes 36 existing expand/repeat integration cases across
all six dtypes and ranks 2, 5 and 64, with 325 frames and 180 complete live Owner
observations. These include raw Bool bits, retained views, source mutation and
release, independent copies and final reclamation. They are finite native checks;
no fresh Torch execution or complete 2154 regression is claimed on the padding
image. An application exactly at the 16 MiB upper boundary was not executed.
The final receipt also leaves independent Owner-capture reference closure
unverified; it does not confuse live assertions with a separate raw-capture replay.
