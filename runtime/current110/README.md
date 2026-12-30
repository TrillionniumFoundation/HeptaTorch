# Complete HIA production source

This profile defines the complete 110-file compact8 production source. The
optional entry reads ordinary source files at the paths listed below. For the
initial integration checkout, run the one-time source transplant below before
using the source or build targets. CI performs that transplant and verifies all
110 ordinary files before compilation; its blob publication step stores the
verified files for a separately reviewed main-branch commit.

| Path | Role |
| --- | --- |
| `source82/tools/current_runtime/source/runtime.hepta` | Complete 4,470-function HIA aggregate |
| `source82/tools/current_runtime/source/units/` | All 64 compilation units |
| `source82/` | All 82 original source-package members, unchanged |
| `client14/heptatorch/` | Complete matching Python client |
| `canonical-client14/heptatorch/` | Complete canonical Python client |
| `tools/current_runtime/build.py` | Original complete builder with the reviewed linker identity |
| `tools/stack_budget/inspect_stack.py` | Unchanged complete stack inspector |
| `PROFILE.json` | Portable file and tool identities; pending native binding |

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

## Pending native binding

`PROFILE.json.expected_native_sha256` is the single pending native-identity
field and is currently `null`. An unknown cold-start outcome supplies no image
identity. A future binding must name a real image built from this exact source;
the entry's fixed profile hash must be updated in the same reviewed change.

An expected hash makes reproduction exact. It does not grant numerical or
whole-PyTorch qualification. Default promotion requires the original compile,
source, numerical, ownership and source-owned acceptance gates at the same
endpoint. Existing `all`, `current-runtime`, `test`, `full-acceptance`,
`r54-native`, and `r54-inspection-v2-source` entries remain unchanged.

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
