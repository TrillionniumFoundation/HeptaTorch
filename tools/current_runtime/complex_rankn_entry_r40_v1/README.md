# Build and use the complex rank-N runtime

This entry restores the complete published HIA source and its matching Python client, cold-builds all 41 native units, runs the original complex32 qualification on that new image, and installs a launcher for user scripts.

## One command

From the repository root, with Python 3 and the pinned native tools:

```sh
make native3941-complex-reproduce \
  HT3941_COMPLEX_COMPILER=/absolute/toolchain/stack-module-compiler \
  HT3941_COMPLEX_LINKER=/absolute/toolchain/stack-linker-session
```

The output defaults to `build/complex3941-r40`. Set `HT3941_COMPLEX_OUTPUT` to an absent directory with an existing parent. The target creates the default `build` parent. `HT3941_COMPLEX_PYTHON` selects Python; isolated mode, disabled site imports and disabled bytecode writes are required. The input packages are committed in this repository; no network or new Torch execution is used.

| Required native tool | Bytes | SHA-256 |
| --- | ---: | --- |
| Module compiler | 729088 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Session linker | 450560 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

The entry checks its own input index, 86 source/qualification package resources and both complete tool files before creating an output directory. It restores 43 native source files, 13 client modules and two build helpers. Every compilation and the link execute afresh; the resulting 41 objects and complete image must match the qualified bytes. All fourteen compiler/linker capacity checks remain in force.

The qualified image is 14,934,016 bytes, SHA-256 `90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de`. Its source has 3,941 functions in 41 units and uses 32,766 external call sites.

## Use the paired client

The output contains `python.py`, `runtime.json`, the complete `source/client/heptatorch` package and `native/heptatorch`. The launcher validates the fixed image and all thirteen client modules, then exposes `heptatorch_runtime.open_session` to the selected script.

Run the included example again with a fresh observation directory:

```sh
python3 -I -S -B build/complex3941-r40/python.py \
  build/complex3941-r40/example.py \
  --output "$PWD/build/complex3941-example-again"
```

A user script can import the paired client and open a native session:

```python
import struct
import heptatorch as ht
from heptatorch_runtime import open_session

raw = struct.pack("<ff", 1.25, -2.5)
with open_session() as session:
    value = session.from_bytes(raw, (1, 1, 1, 1, 1), dtype=ht.complex64)
    print(value.shape, value.dtype.name, value.to_bytes().hex())
    value.release()
    assert session.audit()
```

Run that file with `python3 -I -S -B /path/to/output/python.py /path/to/script.py`. Arguments after the script path are passed through. `open_session` accepts `timeout` and `trace_directory`; a trace directory must be absent. The complete output directory can be relocated together because the launcher resolves its image and client relative to itself.

The current repository frontend and this source snapshot have different complete module contracts. This target selects the thirteen modules restored with the image. It provides one checked entry for this concrete combination.

## Executed qualification and records

The entry runs the unchanged [complex32 public runner](../complex_rankn32_r40_v1/README.md) against the freshly built native products. It requires all eight complex creation/empty controls and all 24 malformed/stale trials, the frozen actual Torch comparison of eight cases and 712 fields, native lifetime checks and complete saved-wire replay.

The launcher then executes two ordinary public-API examples: a nonuniform complex64 rank-5 literal and an empty complex128 rank-64 tensor. These examples retain complete native wire traffic and a clean exit with both streams consumed. They demonstrate the public launch path; they add no independent numerical coverage to the 32-case fixture.

Each phase retains its exact request, complete stdout/stderr and terminal result under `phases/`. The new native build receipt, all fresh test outputs, reference restoration, product pins and example traces remain in the output. `report.json` binds the executed phases and exact products. [RESULTS.md](RESULTS.md) records the actual Make execution and refusal controls.

This target qualifies the specified CPU source/client/image combination. The original 78-case mode-5 assertion remains preserved in its source package. Full source33/original35/F64-view admission and the seventeen complete PyTorch subsystem gates retain their separate requirements.
