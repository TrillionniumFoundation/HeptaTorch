# GELU and F64 joint native runtime

This entry reconstructs one native image containing both the qualified oneDNN
GELU correction and the qualified F64 scalar-broadcast VJP correction. It
replays the published 62-move call partition, combines the exact function
bodies, moves two complete functions, and cold-compiles all 31 units. The
whole resulting executable is fixed to
`ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7`.

The public entry was executed from the original scientific archive in a new
directory. It completed in 28.198 seconds with exit code zero and empty
stderr. All 31 newly compiled object files and the complete executable matched
the earlier qualified joint build. The actual ELF object census counted
32,490 external relocations, leaving 278 of the existing 32,768 positions.

## Rebuild from the repository

Use Python 3.12 or later on Linux x86-64, from the repository root:

```sh
python3 -I -S -B tools/current_runtime/gelu_f64_joint_v1/build.py \
  --output /absolute/new/gelu-f64-joint
```

The default input is the published original scientific packet. An already
available copy of its verified archive can be supplied explicitly:

```sh
python3 -I -S -B tools/current_runtime/gelu_f64_joint_v1/build.py \
  --archive /absolute/path/scientific-atoms.tar.xz \
  --output /absolute/new/gelu-f64-joint
```

The [developer materializer](../joint3892_developer_v1/README.md) extracts only
the 52 necessary original files, verifies their identities, and supplies the
frozen native compiler and linker. This command does not require Torch or a
C++ compiler. It starts 31 native HIA compiler processes and one native linker
process; it does not reuse previously compiled objects.

`--packet`, `--materializer`, `--partition`, `--gelu`, and `--f64` allow the
same verified inputs to reside in separate directories. These options change
locations; the 46 indexed public input files remain fixed by size and SHA-256.
The 37 upstream capsule files also retain their Git blob identities at commit
`e83073dc531fe7d1bd4296c27dc5e1d9d721e4fa`. See [INPUTS.json](INPUTS.json).
The default timeout is 600 seconds per phase, configurable with `--timeout`.

| Output | Contents |
| --- | --- |
| `base/` | Selectively restored original source, tools, client and reference image |
| `partition/candidate/` | Exact replay of the published 62 whole-function moves |
| `gelu/basis/` | Qualified 3,853-function GELU source |
| `f64/` | Qualified 3,852-function F64 source, independently derived from the base |
| `joint/basis/tools/current_runtime/source/` | Combined runtime, manifest and 31 units |
| `joint/source-report.json` | Full-body preservation, inverse checks and fixed placement |
| `cold/` | All fresh objects, executable, compiler/linker streams and build record |
| `elf-census/` | Actual object relocation census and before/after input identities |
| `report.json` | Overall build outcome and exact product identities |

All phase requests, full stdout/stderr and terminal records are retained. A
failed phase leaves its records in the requested output directory. The output
directory must be new. This entry does not replace the default runtime.

## Exact composition

The source chain is:

1. The frozen Joint3892 materializer restores 3,847 core functions and all 31
   units with their original toolchain and fourteen resource limits.
2. [The r36 partition](../joint_call_partition_r36_v1/README.md) replays 62
   recorded placement changes without changing any function body.
3. [The GELU capsule](../gelu_onednn_f32_source_v3/README.md) replaces four
   functions and adds six functions, retaining its oneDNN license and notices.
4. [The F64 capsule](../f64_scalar_broadcast_vjp_v1/README.md) independently
   reconstructs its qualified replacement and five helper bodies.
5. `apply.py` copies those exact six F64 bodies into the GELU source, then
   replays the fixed two-function placement below.

| Whole function | From unit | To unit |
| --- | --- | --- |
| `f64binary_broadcast_vjp_v1` | `scan3920v1_09` | `scan3920v1_18` |
| `f64bcast_constant_seed_v1` | `scan3920v1_09` | `scan3920v1_18` |

The public entry performs no placement search. It checks the fixed assignment
against the original module dependency order, unit budgets and call table.
All 3,852 unaffected GELU-parent bodies remain byte-identical. The six F64
bodies match the previously qualified F64 source exactly. It reconstructs the
complete original GELU aggregate and all 29 original core units as inverse
checks; the two support units remain byte-identical.

| Product | Frozen value |
| --- | --- |
| Core functions | 3,858 |
| Compilation units | 31, including two support units |
| Blocks / instructions | 39,535 / 176,971 |
| Runtime source bytes | 12,572,416 |
| Runtime source SHA-256 | `276d34126d6efbd30b24e9e61b7e0d5a9a92a64ae1c570f1889dfbe7fbedeb89` |
| Manifest SHA-256 | `5b43cd47f889b52768984ec987fb8171f0421ebe8b95a6520e672e91414d8c69` |
| Native executable bytes | 14,483,456 |
| Native executable SHA-256 | `ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7` |
| Maximum stack path / required stack | 388,704 / 392,800 bytes |

The complete object identities and fourteen limits are recorded in
[expected-products.json](expected-products.json). The public entry checks each
fresh object against those identities before reporting success.

## Capacity and dependency checks

Combining the sources without the two final moves would put 261 total function
entries (definitions and imports) into unit 09, exceeding its unchanged limit of 256. The
fixed placement brings that unit to 156 definitions plus 100 imports. Unit 18
contains 122 definitions plus 126 imports, leaving eight function positions
and 1,518 instruction positions. Unit 09 and the GELU unit 16 are still at
their 256-function limit. This is finite capacity for further development.

The unplaced combination would use 32,483 external calls. The two moves add
seven calls and preserve the dependency DAG. The resulting 32,490 calls are
237 fewer than the prior F64-only image's 32,727. These are independently
confirmed counts from the actual 31 ELF objects, rather than only estimates
from source. See [the ELF census](validation/elf-census-v1/report.json).

An earlier nine-function relocation reduced a static call estimate but
created cyclic module imports. The native builder refused it before starting
any compiler. Its exact failure, source placement, successful inverse check
and original scripts are retained under
[validation/failed-nine-function-move/](validation/failed-nine-function-move/)
and [provenance/](provenance/). It is not a successful native build.

The subsequent dependency-aware search checked 4,250 directional closures and
admitted 58 placements. Its original script and complete candidate list are
retained as provenance. The public build replays only the final recorded
two-function placement.

## Executed validation and scope

The [original cold build](validation/merged-cold/build.json) records all 32
native processes. The [public-entry result](validation/public-entry/report.json)
and [complete compact process records](validation/public-entry/records.tar.gz)
record the independent reconstruction through the public command, including
the source checks, compiler/linker records, object comparison and actual ELF
census. Both executions produced the identical whole image.

The same joint image was also executed through the unchanged qualification
matrices, bound by [the same-image report index](validation/qualification/matrix.json):

| Qualification | Actual result |
| --- | --- |
| F32 ELU/CELU/GELU | 2,944 / 2,944; 270,972 wire frames and complete replay |
| F64 L1 original matrix | 266 / 266 |
| F64 scalar-broadcast rounding matrix | 96 / 96 |
| F64 scalar shape, layout and signed-zero matrix | 96 / 96 |
| Additional weighted layout matrix | 24 / 24 |
| L1 boundary and recovery controls | 7 / 7 |
| Strict weighted F64 MSE | 173 / 173 with its original exact policy |
| Frozen F64 DAG | 64 / 64 with its original numerical policy |
| Current-client checkpoint/native/NN/SGD integration | 41 + 14 + 16 + 25 passed; 56 sessions, 1,648 frames |

The [GELU joint report](../../../tests/python_elu_celu_gelu_f32_v1/evidence/current-combined.json)
and [current-client integration report](../../../tests/python_elu_celu_gelu_f32_v1/integration/report.json)
are retained with their executable qualification entry. The MSE and DAG runs
comprise 237 clean sessions and 31,751 wire frames; their
[full controller report](validation/qualification/mse-dag.json) retains the
five successful stages and complete replay checks. The
[L1 reports](validation/qualification/l1/) retain all four exact comparisons
and the boundary controls. Numerical comparison policies and reference
fixtures were not relaxed for the combination.

Each report records its exact Python client snapshot. The L1 matrix retains
its frozen twelve-module qualification client, the DAG matrix retains its
eleven-module client, and the GELU/current integration runs use the latest
twelve-module composition with checkpoint, Mish, SELU, ELU, CELU and GELU.

Cold-build success itself does not execute a tensor operation or Torch.
Numerical qualification belongs to the separately recorded same-image runs.
The source corrections retain the bounded domains documented in their
original capsules. They do not establish unrestricted binary VJP coverage,
an unbounded tensor rank or a complete PyTorch implementation. The full
rewrite's subsystem gates remain separate obligations.

## Licenses and prior inputs

The GELU implementation retains the exact public source capsule and its
[oneDNN license](../gelu_onednn_f32_source_v3/LICENSE.oneDNN) and
[third-party notices](../gelu_onednn_f32_source_v3/THIRD_PARTY_NOTICES.md).
This entry references those indexed files without rewriting or replacing
them. The previously published F64 and materializer entries are unchanged.
