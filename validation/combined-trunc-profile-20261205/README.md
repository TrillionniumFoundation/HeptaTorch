# Combined F64 trunc profile integration

The latest recovery line omitted the profile-selection fix from
`e3a2aa8c19bd69c7e823631ee8f8314b46b5bc46`. Its Current HIA Runtime job
`145533643285` therefore built the quieting profile while the locked Torch
oracle preserved a scalar signaling NaN. The exact comparison failed with
native word `0x7ff8000000000123` and oracle word `0x7ff0000000000123`.
The canonical current800 gate and the separate recovery matrices had passed;
the failure was in the required combined CPU qualification.

This change restores the existing independent reference-only selector before
both combined cold builds. The selector checks the original eleven oracle
provenance conditions, probes scalar and vector F64 values, and chooses only
the implemented `quiet` or `preserve` profile. An explicit conflicting policy,
mixed reference behavior or unsupported output fails. The native result is
never an input to this selection. The original numerical and ownership
comparators remain byte-identical.

## Fresh local execution

Both profiles were rebuilt and tested from an isolated snapshot of
`3533ad04500e268d30e7614200e7cd230c878217` plus this selector integration.
The native source composer, numerical qualifier and build code are unchanged.

| Profile | Oracle environment | Original cases | Input elements | Protocol frames |
| --- | --- | ---: | ---: | ---: |
| `quiet` | AVX2, one thread, default MKL selection | 1,093 | 95,351 | 11,601 |
| `preserve` | AVX2, one thread, `MKL_CBWR=COMPATIBLE` | 1,093 | 95,351 | 11,601 |

Each complete observer returned `SCOPED_PASS`, exited zero with empty stderr,
and retained all eleven provenance checks, exact numerical bytes, physical
Storage/Version reads, input immutability, output lifetime after input release,
square backward, gradient/layout/dtype refusals and stale-owner rollback.
For each profile, two independent native compilations generated the same
sixteen objects and ELF. Every object pair, executable and complete recorded
request/response stream was read back and compared physically.

The quiet ELF is `64b1bd0f7683e1f9abc54fcf089b49480dd2868102f3fa62dddd20543a89cdcf`;
the preserving ELF is `621e7d9288dbe2254425f104821bd9eafd9329aa84955bfbd4d09e344e250458`.
An actual `quiet` request against the preserving oracle exited one, and its
original failure report is retained. Eleven additional selector logic controls
check both valid choices and mixed, missing, corrupt and mismatched observations.

## Retained files and scope

`evidence.json` records the actual selectors, builds, executions and prior CI
failure. `native-execution.tar.xz` contains both fresh build directories for
each profile, their native HIA source units and tool binaries, all original
protocol/owner execution files, the reference installation report, and the
negative controls. `members.json` fixes all 268 member names, sizes, modes and
SHA-256 values; every archived member was read back. The entire installed Torch
environment is not duplicated in this archive.

Two initial compositions caught concurrent edits to an unrelated in-progress
source file and stopped before native compilation; their failure receipts are
preserved. A probe attempted during oracle installation also stopped without
native execution. The successful runs use the frozen snapshot instead.

These results qualify the original finite common CPU observer and this
build-time profile selection. The full current workflow must execute on the
published tree. Automatic native MKL dispatch and full PyTorch contracts remain
outside this change; no canonical or whole-project completion count changes.
