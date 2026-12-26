# Current96 storage dtype increment

This increment reconstructs a fixed native HIA source and its two Python client contexts over the published SOURCE12 six-package assembly. Its native endpoint is **16,453,632 bytes**, SHA-256 `411b8f25b2f357812911436dfede34ebfdfdaec619e53b1c0655548a6e4edfaa`.

## Reconstruct the source and clients

First produce the SOURCE12 base with the existing entry:

```sh
make current96-source
```

Then run the new package with fresh output storage:

```sh
python3 -I -S -B \
  tools/current_runtime/ordinary_current96_storage_dtypes_r46_v1/apply.py \
  --base-assembly build/current96-source \
  --output build/current96-storage-dtypes
```

The storage reconstruction uses its declared 1,200-second, 4-GiB budget. The preceding SOURCE12 entry retains its own 3,000-second, 4-GiB budget. The new CI workflow runs both steps with those budgets.

The output contains `source82/`, matching `client14/`, `canonical-client14/`, `ASSEMBLED_FILES.json`, the complete source/client delta checks, and restored execution records. Keep each client context with this exact native image.

To build the reconstructed source, supply both `--compiler /absolute/path/to/stack-module-compiler` and `--linker /absolute/path/to/stack-linker-session` in the same invocation. The optional path executes the original 64 compiler processes and one linker, preserves the original compiler/linker identities and fourteen limits, and requires the exact native image above. A fresh output directory is required for each invocation.

## Implementation and recorded execution

The ordered increment carries the F32 small-sum and uint8-fill changes, then public half-precision scalar conversion, then signed integer storage. HIA changes cover dtype widths, typed constructor dispatch, descriptor dtype acceptance, and native fill validation. The public clients expose float16/bfloat16 and int8/int16/int32 while retaining their distinct existing bindings.

| Check | Exact result |
| --- | --- |
| Source and clients | 82 source files; two distinct 14-file client trees |
| Typed source | 4,415 functions, 44,827 blocks, 210,217 instructions, 24,254 external calls |
| Source changes relative to SOURCE12 | Seven complete HIA functions in five owners; whole before/after bodies and manifests retained |
| Original cold build | 64 compiler processes and one link; all completed with the original fourteen limits |
| Original 680 fill inputs, per client | 480 captured and matched; 960 original assertions; 200 unsupported |
| Separate half-precision boundaries, per client | 444 of 444 matched |
| Fresh process replay and Owner checks | Complete request/response bytes and all eight resource tables checked |
| Portable package | 365 files, 14,873,069 bytes; 75 logical records restored |
| Default CLI execution | All 82 source files and both 14-file clients reconstructed exactly |

The original 680-case reports retain their failure status because complex32 and four float8 dtypes remain unsupported. The 444-case population is separate. Later integer scalar-boundary work and the separate Mish repair have their own client/source identities and are outside this fixed package.

The default CLI reconstructs source, checks the original typed-unit contracts, verifies forward and reverse transformations, and restores recorded reports. Its actual successful execution did not run a new compiler, linker, native behavior suite, Torch reference, or SOURCE admission. The original cold/native records remain tied to the fixed image and clients recorded in the package.

## Evidence and current scope

[ASSEMBLY.json](../validation/current96-storage-dtypes-r46/ASSEMBLY.json) includes the actual completed CLI request, exit record, exit witness, stdout/stderr, runtime API status, full assembly report, and all 110 output identities. The package's `ARTIFACTS.json` and `PACKAGE_MANIFEST.json` bind its restored source deltas and behavior records to exact bytes. Earlier half/integer failures are preserved in the payload.

The storage package's `apply.py` can be run independently after the published SOURCE12 base. The current96 base's SOURCE12 admission remains its own completed result. The storage increment has no new full SOURCE admission, and the full-subsystem registry remains at 0 of 17 qualified contracts.
