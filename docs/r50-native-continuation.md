# R50 native execution record

## Remote cold build

GitHub [run 52200359247](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52200359247)
passed at `b140a6731d5ad53ec2a8d8e538466953dc26e309`. All 110 restored
source/client files and six malformed-package rejection controls passed.
All 64 compiler children and the linker exited zero without object reuse.
The remote cold build took 50.36 seconds and produced the same image as the
local build: `39ea64c05a5fa0900cf89e89cf967a989469be053d2230e59078ed0f21d57c1c`.
Actual artifacts, job log, metadata and review are under
`validation/current96-r50/CI_52200359247*`.

## Complex live owner and gradient writes

The original complex numerical controller audited after its function-local
tensors were released. New live checkpoints exposed a cast-owner defect.
The six-instruction HIA extension in `tools/current_runtime/gradient_copy_r50`
admits complex64/128 casts through the existing complete graph validator.
Owner, alias, shape, version and write-admission checks remain in force.

Its 64-unit cold build preserved the original 14 limits and ABI. The resulting
16,723,968-byte image has SHA-256
`5e43b650a68cebf9402f93bcd9988f4a1e74ba0803631447044ed0a4c9fde0cc`.

| Execution on that image | Result | Live audits |
| --- | ---: | ---: |
| Original complex numerical controller | 160/160 | End-of-case |
| Same population with live checkpoints | 160/160 | 1,120 |
| Seed/gradient alias, mutation and release | 40/40 | 200 |
| Existing real cast regression | 24/24 | 108 |
| Gradient copy/add and five rejection classes | 53/53 | 375 |

The two 160-case executions use the same population. Their actual PyTorch
reference is 2.10.0+cpu; the separate frozen cast population retains 2.15.0+cpu.
Root recomputed all comparisons, checked 384 complete trace identities/clean
exits and all 110 source members. Full reports, references, transports,
controllers, cold/source records and gradient-write records are archived in
`validation/complex-retained-r50/OWNER_EVIDENCE.tar.xz`, with its index and review.
The unpatched owner failure and canonical client's missing-copy_ failure remain
preserved. The 53-pass result above was the matching-client execution.

## Canonical API completion and half regression

`tools/current_runtime/canonical_copy_r50` now adds the missing `copy_` and
`add_` methods through the same native routes. Only two canonical files change.
On the same `5e43b650…` image, both clients pass the original 53 controls and
39 additional helper/argument cases: 17 refusals and 22 successful operations.
Root rechecked both complete observation sets, warnings, clean exits and all
110 source identities. The original canonical 0/53 failure remains preserved.

The baseline `39ea64c0…` image passes all 318 original low-rank half cases
against the frozen 2.15.0+cpu reference in 16-case shards. Six initial shards
were terminated with signal 9; sequential recovery reran only those shards.
The recovery verifies identical source, clients, build, controller and
reference inputs across all 20 selected shards, then independently recomputes
the original comparer over all 318 ordered observations. There are zero
differences. Original 128-case-session attempts reached the separate
1,200-second outer limit after 160 matching and 192 canonical observations;
these incomplete executions remain recorded. All executions are preserved in
`validation/current96-r50/HALF318_RECOVERY_EVIDENCE.tar.xz`.

`tools/current_runtime/package_r50.py` binds a complete 110-file assembly to its
actual 64+1 cold build before creating a portable archive. Its first execution
reproduced the baseline archive byte-for-byte, including SHA-256
`15bd08c9fd811b83ac53a127e249e455acf0d988241ee13dc3af67b22aec038c`.

The portable default still builds `39ea64c0…`; candidate transformations require
their own combined-image regression. Original-session performance, complete
Owner/wire qualification and full PyTorch subsystem contracts remain open gates.
