# R53 Parameter cast native qualification

`cold.py` runs all 64 original compiler units and one original linker in a fresh
output tree. It requires the complete source qualification, the exact original
toolchain, all 110 source/client pins, and all 14 unchanged limits. It reuses no
objects and retains all original process receipts, including a failed build.

`run.py` binds the complete fresh build and original object bytes before running
the unchanged R52 Parameter controller on canonical-client14 and client14. The
population remains 33 cases per client, with the original plan SHA256
`12e8fcae08661ec4227b48cf451d6661e8aabcd98d4808d3461e1ea4cb9d5459`.
The runner is the exact original 16,547-byte R52 file with SHA256
`7301fbb1062b73ca7b25741b657d44f374e8cb93d9ecd6817a1bc0fa3ce081f4`.

The existing typed-owner wrapper and original independent wire reader are
reused without changes. Native stderr must remain empty. The host wrapper only
recognizes the already documented exact ComplexHalf compatibility warning;
it does not change the native stderr gate or any original case expectation.

The prior typed-owner image `0ab903cf…` has an actual 29/33 result on each client.
The failed cases are `float16_strided`, `bfloat16_strided`,
`float32_control_source0`, and `float32_control_source1`. Every failure-time Owner
audit succeeded. The complete reports and frame bytes are retained with their
original failure statuses.

The Parameter qualification is a separate 66-case execution. Broader qualification
must come from the frozen 842-case integration entry on the same image. It includes the
original 680 cases, typed-owner 38 cases per client, Parameter 33 cases per
client, six clear cases per client, and four shared-gradient cases per client.
This package does not claim an 842-case pass from its own 66-case result.

## Current measured result

The complete fresh 64-object build succeeded with native SHA256
`b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6`.
The image is 16,764,928 bytes, leaving 12,288 bytes under the original 16 MiB
limit. All 65 compiler/linker processes exited successfully with both EOFs and
empty stderr; all 110 source/client inputs remained unchanged.

The complete original 33-case native qualification then passed on both clients:

| Client | Typed-owner baseline | Current combined image | Current frame pairs |
| --- | ---: | ---: | ---: |
| canonical-client14 | 29/33 | 33/33 | 4,230 |
| client14 | 29/33 | 33/33 | 5,652 |

The current 66-case execution contains 9,882 complete request/response pairs and
exited with status zero. The original four failing cases per client now pass
their existing full contracts, including exact native gradients and complete
Owner cleanup. The original controller, case plan, and native stderr gate were
not edited. The current image also contains the highcomplex changes, and the
baseline's client/source identities remain distinct in the evidence.

`package.py` preserves the complete source tree, fresh objects, linked image,
baseline failures, current native records, every controller dependency, and
selected intermediate source results. `readback.py` reads every archived member,
binds all 110 source/client files and 65 fresh build processes, and independently
rechecks all 132 baseline/current native processes with the original R52 reader.
It recomputes the reader's exact Parameter data, alias, gradient, shared Version,
release, and Owner expectations from the captured wire records.

No acceptance count, test plan, native limit, or historical failure is rewritten.
Source qualification, cold-build qualification, this finite 66-case execution,
and the broader integration execution have distinct records.
