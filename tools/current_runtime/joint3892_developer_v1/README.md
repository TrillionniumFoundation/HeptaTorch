# Joint3892 native development workspace

`materialize.py` extracts the complete native build inputs for the frozen
Joint3892 image into a fresh directory. The original scientific packet restores
96,765 files and 2,237,663,503 bytes. Development needs 52 of those files,
totaling 41,337,840 bytes: the full 3,847-function HIA source, all 31 compilation
units, the original builder and stack inspector, two native tools, the native
image, the original build record, and the matching twelve Python client modules
and profile.

The extractor verifies the original 37,604,812-byte compressed archive and
73,638,406-byte manifest, scans its entire member namespace, and writes only
the selected files. The unselected history still contributes decompression
time but does not consume restored disk space. Every selected byte and original
mode is checked. Original packets and the default runtime remain unchanged.

## Materialize and build

Run from the repository root with Python 3.12 or later and a new output path:

```sh
python3 -I -S -B tools/current_runtime/joint3892_developer_v1/materialize.py \
  --output /absolute/new/joint3892-development --build
```

Omit `--build` to extract without starting a compiler. `--packet PATH` selects
a separately checked out `abs_softplus_logsigmoid_joint_v1` packet. Alternatively,
`--archive PATH` uses an existing original `scientific-atoms.tar.xz`, checking
its entire byte count and digest. Failed attempts and their logs are preserved.

| Output path | Contents |
| --- | --- |
| `source/tools/current_runtime/source/` | Full HIA source, manifest and 31 units |
| `source/tools/current_runtime/build.py` | Frozen complete native builder |
| `source/tools/stack_budget/inspect_stack.py` | Original stack checker |
| `toolchain/` | Native module compiler and session linker |
| `native/heptatorch` | Original Joint3892 image |
| `client/heptatorch/` | Matching frozen twelve-module client |
| `reference/` | Original build record and client profile |
| `report.json` | Selected inventory and current materialization result |

`--build` executes the unchanged frozen builder, 31 native compiler processes
and the native linker. Every resulting object and the complete image are
compared against the original recorded identities; the original resource
limits are checked. Complete process streams remain in `cold/`. The controller
request, stdout, stderr and terminal record are retained alongside them. The
default timeout is 600 seconds, configurable with `--timeout`.

The fixed image SHA-256 is
`aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`;
the full source SHA-256 is
`d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc`.
The client predates the later frontend-only SiLU and HardSigmoid/HardSwish
additions. A newer client requires its own composition validation.

Materialization alone starts no compiler, linker, runtime or Torch process.
The optional cold build starts the compiler and linker and performs no
numerical test. It does not transfer numerical qualification or close any of
the seventeen full-contract subsystem gates.

## Extraction controls

```sh
python3 -I -S -B tools/current_runtime/joint3892_developer_v1/test_materialize.py
```

The controls exercise selective output, shared-atom copies, corrupted bytes,
duplicate members, missing inputs, traversal, symlinks, output collisions,
trailing archive bytes and duplicate JSON keys. The actual frozen 31-unit
cold build is a separate execution recorded in `report.json`.

## Executed cold build

The final extractor was run against the complete frozen packet on the native
Linux x86-64 build host. The [materialization report](validation/report.json)
records all 52 selected files and their identities. The [cold build record](validation/cold/build.json)
records 31 fresh compiler processes and one native linker process, all 31
matching object files, the matching whole executable, and the fourteen original
limits. The [request](validation/cold-request.json),
[terminal result](validation/cold-terminal.json),
[stdout](validation/cold.stdout), and [stderr](validation/cold.stderr)
retain the controller execution. It completed in 19.0852766 seconds with exit
code zero and empty stderr. This run used `materialize.py` SHA-256
`82511286c310d24d86cf83d0ee4a685000d4e13368f7c777f65ba8ebb1b97ddc`.
