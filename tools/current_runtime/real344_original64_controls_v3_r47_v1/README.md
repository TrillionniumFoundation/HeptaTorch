# Real344 original64 cold controls, record adapter V3

This package freezes the original 21 control and failure-record files for a proposed cold build of the exact 7f855 source. V3 has not completed its full Python preflight and has not started a compiler, linker, or native test. All execution qualifications remain pending.

## Frozen source and execution limits

The source is `r47-real344-cast-composition-cast-v1/proposal-v4`, with original source index 37,315 bytes / SHA256 `7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238`. Its original source-only execution passed. That result does not qualify a cold build or any behavior population.

The declared cold task keeps the original 600-second / 4-GiB cgroup budget, all 64 compiler processes and the one linker process, each original 120-second child budget, the 16-MiB image cap, and all 14 original limits. `COLD.py` remains 6,852 bytes / `e6a359d141ab52c7712e6d461d0ffc1fedcc7492c02838f142bb4828e79dabf1`. The entire original 65-product verifier is unchanged.

The original compiler is 729,088 bytes / `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the original linker is 450,560 bytes / `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. This package contains their fixed references, not copies of the executables.

## Preserved failures

V1's actual read-only preflight exited 1 after 203.78782910300652 seconds. Its boundary selector expected one whole-model return marker, but that marker also occurred in another function. The exact V1-to-V2 control inverse is included. The original V1 report and outer actual record remain at the immutable host paths and identities listed in `MANIFEST.json`; those two original files are referenced rather than copied into this package.

V2's actual read-only preflight exited 1 after 211.56256809897604 seconds, without a timeout, compiler, linker, or native process. It rejected the recomputed `EXACT_COMPONENT_COMPOSITION_PROOF.json`. All eight original V2 preparation/preflight files are included unchanged, including the complete 524,766-byte report and both output streams. The unprojected recomputed V2 proof was not saved, so this package does not claim a field-by-field comparison of that missing temporary value.

The source verifier's original 4,971-byte high120 routine iterates an unordered two-element set when assembling one record array. The recorded array contains the eight `cast_record_gate` lines followed by the eight `cast_options` lines. V3 explicitly accepts either of these two whole-block enumeration orders. It verifies every line and each block's internal order, then requires the complete projected proof bytes to equal the frozen original proof. A missing or duplicate line, an internal reorder, a changed function, or any other changed proof field is rejected.

V3 preserves the original SOURCE, model and verifier bodies. Its complete V2-to-V3 inverse includes the whole before/after adapter texts, five exact edits, the frozen verifier and proof texts, and the bounded cached checks of both permitted orders and six rejected mutations. These cached checks are not a successful Python preflight, source execution, cold build, or native test.

## Contents and use

The 13 control files preserve the explicit absolute host paths and the original request, launch, source-chain references, and full control inverses. The eight V2 actual files preserve their original bytes. `MANIFEST.json` identifies every original file and its source path; `LOCK.json` binds every package member except itself, including the manifest.

This is an immutable pending-control and record package. It is not a portable source materializer and has no default execution command. Copying it into a checkout does not recreate the separately pinned source, tools, source authorities, or historical chain dependencies. Those dependencies must be read and verified before executing any declared task.

The separate materializer and its input were transferred to the authorized host but had not been run when this package was frozen. The V3 controls had not yet been materialized at their declared absolute paths. Its eventual read-only preflight uses a separately declared 600-second POSIX supervisor and 4-GiB address-space limit; that is not the cold task's cgroup observation. Only a later successful explicit cold execution can produce the new native endpoint.

The single native window was held by the independently declared client-overlay matching196 task when this package was frozen. No V3 preflight or cold task is started by publication. Earlier 0aac/158, 22c/a9b, 318, 196, or external runtime results are not transferred to this source.
