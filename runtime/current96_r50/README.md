# R50 portable HIA source and cold build

This package makes the current cast/half source directly buildable from a fresh
checkout. `SOURCE.tar.xz` contains all 82 source files, the 14-file matching client,
and the 14-file canonical client. `SOURCE_INDEX.json` pins every member and the
expected executable. The archive is 2,530,956 bytes; its contents total 32,682,256
bytes. No intermediate source-generation chain is required to build it.

## Build and use

On Linux x86-64 with Python 3.12 or newer:

```sh
make r50-native HT_R50_OUTPUT=/tmp/heptatorch-r50
# Or invoke the entry without Make:
python3 -I -S -B tools/current_runtime/r50.py --output /tmp/heptatorch-r50
```

Use a fresh output directory. The entry restores the pinned compiler and linker,
verifies all 110 source/client files, and runs the unchanged cold builder with
64 compiler processes and one linker. Each stage has a 600-second wall limit and
4-GiB address-space limit. These local limits are recorded explicitly.

The executable is `native/heptatorch` relative to the output directory. The client
directories are `candidate/client14` and `candidate/canonical-client14`. Add one
to `PYTHONPATH` and pass the executable path to `heptatorch.TensorSession`.
`REPORT.json` identifies the image, complete build, and resource limits.

To inspect the source without compiling:

```sh
make r50-source HT_R50_OUTPUT=/tmp/heptatorch-r50-source
```

Both `--compiler` and `--linker` can be supplied together to reuse local tools.
Their identities are recorded by the original builder; the package still requires
the expected final executable bytes.

## Source and image

This is the published alpha-equivalent block-sharing successor of the
`41fabec9...` half-query/SSA assembly. It retains all functions, interfaces,
clients, 64 units, and fourteen compiler/linker limits.

| Property | Earlier half-query image | R50 capacity source |
| --- | ---: | ---: |
| HIA functions | 4,455 | 4,455 |
| Basic blocks | 44,691 | 44,226 |
| Instructions | 211,306 | 210,487 |
| Executable bytes | 16,773,120 | 16,707,584 |
| Free bytes within the original 16-MiB limit | 4,096 | 69,632 |

The executable SHA-256 is
`39ea64c05a5fa0900cf89e89cf967a989469be053d2230e59078ed0f21d57c1c`.
Block sharing saves 65,536 executable bytes, providing room for subsequent native
compatibility fixes. The source archive SHA-256 is
`15bd08c9fd811b83ac53a127e249e455acf0d988241ee13dc3af67b22aec038c`.

## Validation scope

[Entry records](../../validation/current96-r50/) contain the actual source
restoration, six malformed-package rejection controls, and fresh 64+1 build.
Traversal, absolute names, duplicate members, symlinks, member-content changes and
archive-content changes fail before the output directory is created.

Numerical/API observations and complete Owner/wire validation are separate gates.
The earlier `4966179e...` image's historical 318/318 results remain tied to that
image. R50's build record establishes the native build and capacity change.
High-rank half gradients, retained complex casts, and the complete frozen cast
population remain explicit integration work. The full PyTorch registry is 0/17.
