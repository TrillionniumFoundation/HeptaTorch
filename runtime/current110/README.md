# Complete HIA production source

This profile contains the complete 110-file compact8 production source at ordinary
repository paths. Normal checks and builds use these files directly. The
source transplant described below supports recovery of an incomplete checkout.
The successful independent cold build is documented in
[the production build guide](../../docs/current110-production-build.md).

| Path | Role |
| --- | --- |
| `source82/tools/current_runtime/source/runtime.hepta` | Complete 4,470-function HIA aggregate |
| `source82/tools/current_runtime/source/units/` | All 64 compilation units |
| `source82/` | All 82 original source-package members, unchanged |
| `client14/heptatorch/` | Complete matching Python client |
| `canonical-client14/heptatorch/` | Complete canonical Python client |
| `tools/current_runtime/build.py` | Original complete builder with the reviewed linker identity |
| `tools/stack_budget/inspect_stack.py` | Unchanged complete stack inspector |
| `PROFILE.json` | Portable file and tool identities |

The source-origin index is 42,712 bytes with SHA-256
`b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c`.
All 110 files, totaling 32,967,803 bytes, are preserved byte for byte.
The aggregate has 4,470 functions, 44,441 blocks and 210,404 instructions.

## Verify the source

From the repository root:

```sh
make current110-source
make test-current110-entry
```

Verification checks every member, the complete aggregate against all 64 unit
bodies, imports, exports, signatures, effects, and the module dependency graph.
It retains the original 14 limits and rechecks complete input bytes and file
versions. No HIA compiler, linker, native tensor session or Torch process runs.

## Optional cold build

Supply the two exact existing tool files explicitly:

```sh
make current110-native \
  HT_CURRENT110_COMPILER=/absolute/path/to/stack-module-compiler \
  HT_CURRENT110_LINKER=/absolute/path/to/stack-linker-session \
  HT_CURRENT110_OUTPUT=/absolute/fresh/build/current110
```

| Tool | Bytes | SHA-256 |
| --- | ---: | --- |
| Compiler | 729,088 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Linker | 450,560 | `9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322` |

A missing or different tool is rejected before the output directory is created.
The original builder makes all 64 compiler calls and one linker call, keeps
the 120-second individual deadlines, and checks every object and the complete
stack-path bound. Its sole change is the linker SHA-256 constant. Output is
create-only; failures preserve the original builder's report and saved streams.

`CURRENT110_ENTRY.json` records a build-only result. This command does not replace
the original supervised 600-second / 4-GiB build gate or any original numerical,
owner, capture/replay, original32, or original3043 acceptance gate.

## Select a client explicitly

```sh
python3 -I -S -B tools/current_runtime/current110.py client-path --client matching
python3 -I -S -B tools/current_runtime/current110.py client-path --client canonical
```

Each command verifies the entire package and prints the selected directory for
an application to add to its import path. It does not replace `bindings/python`.
Native sessions still need an explicit image and its exact expected hash.

The matching `_tensor.py` is 199,374 bytes:
`05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd`.
The canonical file is 144,288 bytes:
`c7644a29ee40a6c1fff9fbc4bfb51629f898cfb1b5534ac6c4989169f14b8a9a`.

Generated CPython bytecode caches for tracked modules are ignored by the
inventory. The entry compiles its builder from verified source bytes and never
executes these caches. Missing members, extra source files, symlinks, and changed
bytes are rejected.

## Actual native build and acceptance

Independent CI run [52856782527](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52856782527)
compiled all 64 units and linked the complete image from this source. The image
is 16,756,736 bytes with SHA-256
`8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d`,
leaving 20,480 bytes under the original 16-MiB cap. All 65 fresh tool processes
completed, and the original 14 limits remained unchanged.

The portable input profile keeps `expected_native_sha256` null. The actual
supervised build records supply the executable identity for subsequent machine,
API and numerical gates. Independent CI run
[52858865631](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52858865631)
reproduced the same image, checked all 64 machine objects and all 8,371 function
paths, and verified the complete original 65-process trace. The longest path is
463,760 bytes and the stack requirement is 467,856 bytes, including the original
4,096-byte reserve. Complete original reports and the original compressed proof
are retained in `tools/current_runtime/current110_ci_evidence/run52858865631`.
The original API112, copy112, fixed208 and numerical975 populations are separate
application acceptance steps; their current CI adapters use a fresh same-run
build and machine result.

Default promotion requires the original compile, source, numerical, ownership
and source-owned acceptance gates at the same endpoint. Existing `all`,
`current-runtime`, `test`, `full-acceptance`, `r54-native`, and
`r54-inspection-v2-source` entries retain their current behavior.

## One-time source transplant

`SOURCE_TRANSPLANT.json` and `tools/current_runtime/materialize_current110.py`
preserve the exact recovery of these ordinary files from the already committed
R54 source archive. Recovery checks all 110 original files, replays all 58
complete forward and reverse edits, verifies the final 110-file profile, and
runs the original complete source checker. It executes no historical controller.

For a checkout that does not yet contain the ordinary source members:

```sh
python3 -I -S -B tools/current_runtime/materialize_current110.py \
  --output /absolute/fresh/current110-source --install-missing
```

The fresh package is published atomically. The optional checkout fill creates
only missing, fixed source paths under `runtime/current110`; every existing
member must already be byte-identical. It never overwrites a source file.
A failure during that fill leaves the complete fresh package and any created
files for diagnosis, and reports failure. The entry does not automatically
invoke recovery: normal builds use the ordinary production files directly.
