# Reconstruct and cold-build the complete HIA2019 source

This entry point runs the original source constructors, beginning with the
35-stage rank-N source pipeline and ending with the combined typed-view VJP
source. It preserves every constructor's source admission and actual process
streams. The result must have 2,019 functions, 6,327,497 bytes and SHA-256
`0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`.

Source construction:

```sh
python3 -I -S -B tools/current_runtime/source2019_v1/build.py \
  --output /new/source2019
```

For a complete application cold build, add the pinned native compiler and
32-MiB linker. Each object is compiled anew and the existing stack inspector
checks the final linked image.

```sh
python3 -I -S -B tools/current_runtime/source2019_v1/build.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker32 \
  --output /new/source2019-native
```

The final source is `aggregate.hepta`; the executable and full native build
receipt are `native/heptatorch` and `native/build.json`. The top-level
`report.json` records all source stages, subprocess exits, complete stdout and
stderr files, source identities and build status. Failed stages retain their
partial outputs and original process streams. Retries use a new output directory.

## Toolchain

The tools are byte-pinned to the compiler and linker used by the existing
combined2019 build. The [source-build workflow](../../../.github/workflows/hia-source2019.yml)
rebuilds both tools from Hepta commit
`f33d8da316de8fdf27b504371f1a5310997ff548` before invoking this entry point.
The bootstrap uses Python and GNU ld for its initial seed.

A local invocation can supply existing tools with the required full hashes.
Such an invocation records `native_toolchain_rebuilt: false`: matching bytes
alone do not claim a new toolchain bootstrap.

## Scope

`PASS_COMPLETE_SOURCE_BUILD_ONLY` means that unchanged source constructors
produced the full pinned source. `PASS_NATIVE_BUILD_ONLY` additionally means
that all 37 native units were compiled and linked in this invocation. Neither
status executes PyTorch reference cases or transfers numerical qualification.

This source route has its own receipt. The existing combined2019 ancestry
reader additionally requires actual cold builds of every predecessor and
child image. Those gates remain in the HIA2019 base and extension workflows.
The full PyTorch acceptance counters remain unchanged.

