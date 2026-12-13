# Shared native floating-point arithmetic and unary operations

This HIA image combines the complete arithmetic1551 and unary1557 sources.
F32 and F64 `add`, `sub`, `mul`, true division, `neg`, `abs` and `sign` now use
one complete executable. The original numerical function bodies are unchanged.

The outer dispatcher handles unary opcode170, then169, then arithmetic
167,166,165,164. The composer preserves the complete arithmetic dispatcher in
`rankn_f32_unary_previous_command`. It proves a full byte inverse to each
parent, including exact function order and all bytes outside the wrappers.

| Fixed artifact | Identity |
| --- | --- |
| HIA functions / freshly compiled objects | 1,563 / 30 |
| Complete HIA source SHA256 | `38fa97a5dd2dba7c1a21335e83ea44cf404080d26265f74cc5aee04aa712fb4a` |
| Manifest SHA256 | `9f526c932f42dca73bd6ce00a9f5a7e6800c965cda9f8338d4ac4712468de89d` |
| Native ELF SHA256 | `6bcea370d3864554b85322b072a75715f2cd5759f613b0600118a5bc16d8f0b6` |
| Native ELF length | 6,361,088 bytes |

Both full ancestor reconstruction and complete SHA-pinned parent-input
composition produced the same aggregate. Two independent full cold builds
reproduced every object and the ELF; each executed all30 compiler processes
and its linker. The independent build reader checked97 byte-identical output
files and distinct original process observations and source directories.

## Complete same-image execution

The original case checkers and byte replay adapters are imported from complete
SHA-pinned files. Their numerical, geometry, storage, lifetime, framing and EOF
predicates remain unchanged. Every family below actually executes this1563 image.

| Original family | Native inputs | Calls | Result words |
| --- | ---: | ---: | ---: |
| F32 add/sub/mul | 496 | 1,488 | 8,742 |
| F64 add/sub/mul | 512 | 1,536 | 11,814 |
| F32 true division | 572 | 572 | 7,538 |
| F64 true division | 588 | 588 | 8,562 |
| F32/F64 neg/abs/sign | 564 | 1,692 | 16,308 |
| Total | 2,732 | 5,876 | 52,964 |

The native executions retain16,976 frames and16,804 complete Owner observations.
The original unary reference contains570 inputs. Its six large-empty constructor
differences remain explicit and are separately exercised as status2 refusals on
this unchanged constructor; they are excluded only from the original admitted
unary execution population, never from the reference or open-contract accounting.

The independent replay checks full physical bytes, input immutability,
independent output Storage/Version, survival after input release and final
reclamation. The actual-Torch comparison covers all eleven output snapshot
fields. The binary-family reference records are existing exact source-bound
records; both division references and the unary reference are freshly collected
with the fixed official2.15.0+cpu wheel, AVX2 and one thread. Reference provenance
retains each parent's precise checks; the three-file loaded-member checks are
not described as complete installation provenance.

Additional controls execute142 protocol/dtype refusals,40 retained-view calls,
8 actual allocation failures with later smaller requests in the same processes,
and all six open constructor differences. One transaction dispatches14 operations
across all six floating-point opcodes. Two late wrong-dtype transactions roll
back their complete committed Owner. Full control replay consumes429 frames and
500 Owners. Six source mutations and damage to every output snapshot field are
rejected separately.

[qualification.json](qualification.json) binds the original compact result
reports, their hashes, and exact source/image identities. Complete raw build,
native and reference records remain in the indicated execution directories;
this change does not add another large evidence archive or claim those scratch
directories are durable published artifacts.

## Reproduce

Use the fixed compiler/linker from the
[portable toolchain](../rankn_toolchain/README.md) and fresh output directories:

```sh
python3 -I -S -B tools/current_runtime/rankn_float_core_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker --output /tmp/float-core-cold

python3 -I -S -B tests/rankn_float_core_v1/qualify.py \
  --family f32_binary --binary /tmp/float-core-cold/native/heptatorch \
  --build-report /tmp/float-core-cold/native/build.json --output /tmp/core-f32

python3 -I -S -B tests/rankn_float_core_v1/qualify.py \
  --family f32_binary --replay /tmp/core-f32 \
  --build-report /tmp/float-core-cold/native/build.json --output /tmp/core-f32-replay.json
```

Run the other complete populations with `f64_binary`, `f32_div`, `f64_div` and
`unary`. `compare_reference.py` accepts the same `--family`, the native
`--execution`, `--build-report`, original `--reference`, official `--wheel` and
a fresh `--output` JSON path. It independently replays the native records before
joining every result with the unchanged original reference reader.

`controls.py --binary ... --build-report ... --output ...` executes the complete
mixed and inherited controls. Replace `--binary` with `--replay` to consume the
original control traffic and Owners without rerunning the executable.

`test_validation.py --arithmetic-parent ... --unary-parent ... --output ...`
checks the complete source inverses, damaged wrappers and output-field refusal.
The optional parent files for it and `build.py` must contain the entire fixed
arithmetic1551 and unary1557 aggregates. They save ancestor reconstruction work;
every application object is still compiled afresh. Omitting them reconstructs
both full parents from the committed sources.

The interface remains bounded CPU, rank0–64, same-dtype operands, unit alpha,
and no autograd. General dtype/scalar promotion, out/in-place variants,
accelerators, full original35/F64 admission and canonical promotion remain open.
This finite combined execution changes none of the full PyTorch declaration or
system closure counts.
