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

## Complete constructor input binding

The coordinator binds its own source, the fixed rank-N pipeline manifest and
every repository input named by that manifest before running any constructor.
It also records every ordinary file in each direct constructor package, with
its whole-file identity and exact package census. Final checks reject changed
or missing files, a changed package census, and attempts to replace an already
bound identity. The original constructor programs and source-stage expectations
remain unchanged.

This closes the previously observed omission of constructor-relative HIA
kernel inputs from the parent coordinator's input map. The separate default2269
execution checkpoint retains those exact original kernels and their declared
identities. A fresh source reconstruction with the updated coordinator bound
751 complete inputs across 17 constructor packages, including all 507 fixed
pipeline repository inputs, and reproduced the exact2019 source above.

`observed-input-bindings.json` records that run and four isolated negative
controls using a copy of a real constructor kernel: changed bytes, a missing
file, an added package file, and rebinding a changed file. Each control is
rejected while preserving the original input identity.

```sh
python3 -I -S -B tools/current_runtime/source2019_v1/verify_inputs.py \
  --build-directory /absolute/completed/source2019 \
  --output /absolute/new/input-controls
```

The report states the admitted input scope explicitly. It does not claim that
every possible transitive dependency has been discovered, and this observed
source-only run does not transfer numerical or native execution qualification.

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

