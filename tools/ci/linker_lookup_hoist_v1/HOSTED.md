# Independent native lookup-hoist CI

The workflow `hia-linker-lookup-hoist-native.yml` compiles and links the fixed
parent and lookup-hoisted HIA sources, then alternates six executions of the
exact reversed 54-object request. The candidate must reproduce all output
bytes in each of its three runs within the unchanged 30-second case deadline.

## Fixed inputs and scope

The 292,156-byte bootstrap capsule contains the complete fixed compiler and
bridge, their original provenance, and the whole 582-member archive readback.
Its SHA-256 is
`9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641`.
The two bootstrap executables are explicit retained inputs; this workflow
rebuilds the parent and candidate HIA linkers. It does not claim to rebuild
those bootstrap executables.

The bootstrap capsule was constructed after a complete read of retained
Actions artifact 17126833196 from successful run 50070269056, attempt 1.
All original member hashes, modes, CRC and EOF were verified. That whole
22,513,791-byte original remains in Library; the capsule is committed with
the producer so future runs need no artifact download or Actions token.

The entire 13,600,076-byte request is retained in four ordered gzip parts.
The reader checks each part, the full compressed hash, one complete gzip
stream with CRC/EOF, and the complete decompressed hash
`ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100`.
This is the same input as the earlier desktop timeout.

## Source and execution checks

`ci-inputs.json` binds all 21 fixed source/input files. The new
`build_bootstrap.py` is a completely reversible adaptation of the unchanged
archive-based `build.py`. All four native compiler/linker invocations,
120-second build deadlines, whole source derivations, process observations
and native output checks remain byte-identical. The original archive-based
entry point remains available.

`run.py --plan` checks all fixed bytes, rederives the whole new builder and
decompresses the original request without executing native code. The normal
run then records two actual Python stages, four newly executed native build
processes and six newly executed comparison processes. The candidate image
must match
`02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33`.
Every complete source, bootstrap input, native input/output, process birth,
actual executable and terminal is retained in the workflow artifact,
including failure outputs.

The source and performance results are host-specific. The six comparison
runs link an application; they do not execute its Tensor cases or supply
Generator131, full original35 or complete PyTorch qualification.

