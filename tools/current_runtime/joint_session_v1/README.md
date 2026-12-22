# Reproducible joint session: phase 1

This stage composes exact F32 SGD, complete F64 leaf/view validation,
binary64 SGD learning rates, axis-sensitive log-softmax backward and
read-only capability discovery on the newer peer HIA runtime. All tensor
arithmetic and graph operations execute in native HIA.

| Product | SHA-256 or value |
| --- | --- |
| Complete peer parent | `73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586` |
| Complete joint source | `c2f312042533e5e942b52d74513410de13154ca9fdd2838e64e4a8ba0e7ace00` |
| Joint manifest | `9c21ceb1d37a976ebf1827e326e421f9b7f84bfe0b1da7b7cb217f856f06e347` |
| Native executable | `c22c747bb74a1b13c10c42a3715e83ab57e3673e97a91c8befa24f8e41279934` |
| Functions / compilation units | 3,893 / 35 |
| Actual ELF external-call relocations | 32,728 / 32,768 |
| Capability version / feature word | 1 / 2003 |

`expected-products.json` fixes all 35 objects, compiler and linker, source,
native image, stack analysis and 14 unchanged builder limits. Two independent
cold builds reproduced every complete object and executable byte. The second
run executes the public entry point below. Neither reused an object.

## Rebuild

Reconstruct the complete parent through
[`merged_peer_source_r39_v1`](../merged_peer_source_r39_v1/README.md), then run:

```bash
python3 -I -S -B tools/current_runtime/joint_session_v1/build.py \
  --peer-basis /absolute/path/to/merged-peer-source \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-joint-build
```

The new output directory contains `cold/heptatorch` and complete process
receipts. The wrapper composes every source unit, cold-compiles all units,
checks the fixed products and inspects actual ELF relocations. Its build
status is `PASS_JOINT_SESSION_COLD_BUILD`; numerical qualification is a
separate result. `composition.py` validates full function coverage, signatures,
providers, imports and module dependencies through the pinned parent builder.
Explicit whole-function moves retain their original bodies.

The complete build archive under `evidence` retains both cold builds, full
parent and composed source, native tools, objects, linker input and process
records. `files.json` maps original relative paths to content-addressed
members under `objects/<sha256>`; identical bytes are stored once with both
original path mappings. Its receipt records full readback verification.

## Protocol and numerical qualification

Opcode `61000` provides read-only discovery. Version field 1 equals `1` and
fields 2 through 7 are zero. Malformed fields return status 7. The advertised
F64 scalar64 SGD opcode is `61130`; peer `60130` gradient mode, `60132` resize
and `60133` warning events keep their original meanings. The frontend queries
discovery before mode synchronization and gates features on explicit results.
Only separately pinned legacy images may use legacy scalar64 `60130`.

| Frozen modern-client-v4 matrix | Result |
| --- | ---: |
| Exact-byte independent SGD differential | 266/266 |
| Native rejection, strided lifetime and concurrency | 20/20 |
| Original SGD regressions with declared successors | 25/25 |
| Owned gradient-reference and closure lifetime | 12/12 |
| Public capability and integration controls | 24/24 |
| Separate raw capability protocol controls | 49/49 |

The first five matrices retain 34,738 native frames. Raw capability controls
retain three complete native sessions. Numerical expectations are unchanged;
an obsolete atomicity fixture's 24/25 failed attempt remains beside its
explicit owned-reference successor. Full numerical evidence and isolated
replay are documented in
[`MODERN_PHASE1.md`](../../../tests/python_sgd_maximize_v1/MODERN_PHASE1.md).

Phase 1 retains a visible F64 ordinary-binary `no_grad` gap: mode control
works but those operations can still record a graph. Later selection,
partition-group, mode and automatic lifetime changes require their own
qualification. Default runtime promotion, the full optimizer contract and
all 17 full PyTorch rewrite gates remain open.
