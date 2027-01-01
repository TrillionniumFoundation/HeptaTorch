# Public legacy SGD with empty zero-stride tensors

## Result and exact patch

This isolated HIA candidate changes one comparison in the complete function `tb221_contiguous`: `compare.gt(b41,b42)` becomes `compare.ge(b41,b42)`. The signed maximum check, complete family guard in `tsgd229_step`, all other statements, and all other 4,482 core functions remain byte-identical.

The unchanged original HIA VM executed all six predeclared Half/BFloat16 cases at ranks 5, 17, and 64. Each sent complete public opcode 220 and 229 records through the actual `entry` function. Public 220 succeeded and established family 220 with a defined empty gradient. Original 229 returned status 7 before the updater. The candidate returned status 0, increased the base version from 0 to 1, and retained the complete gradient identity and version.

This is a source-model result for six fixed layouts. Native execution, Torch execution, outer Owner allocation/drop/rollback, aggregate cgroup qualification, SOURCE/Core grants, and new declaration qualification remain unperformed.

## Guard domain and public family

The fixed CP151 empty-tensor implementation admits a valid empty contiguous layout with zero strides. The additional high-rank validator still required strictly positive strides, causing this public legacy SGD refusal.

The separate source checker verifies complete runtime forward/reverse reconstruction and all 4,483 bodies. Its exact unsigned 64-bit comparison partition is:

| Predicate | Accepted loaded stride |
|---|---|
| Original lower bound and unchanged upper bound | 1 through 9,223,372,036,854,775,807 |
| Candidate lower bound and unchanged upper bound | 0 through 9,223,372,036,854,775,807 |
| Added set | Exactly zero |

The checker binds the unchanged `te_contiguous` definitions. Its nonempty expected-stride recurrence starts at one and retains positive-dimension and bounded-product checks; a newly admitted zero stride satisfies that source geometry only on a size-one axis, contributing zero to the address. The empty branch retains its count, length, and offset checks. This is the exact changed loaded-stride guard with source invariants, not a universal tensor/SGD proof.

Five actual source mutations were rejected: reversed lower comparison, restored zero exclusion, admitted 2^63, removed signed maximum, and OR bypass. The check exited zero in 1.365985822 seconds with 10 CPU seconds, a 15-second alarm, a 30-second outer bound, and 256 MiB address space. It did not execute the VM.

The public frame selects family 220; successful opcode 220 establishes and persists the defined gradient. Directly invoking an internal backward helper can instead leave a defined gradient with family zero. The original 3,096-byte `tsgd229_step` remains unchanged: its entry permits zero for the no-gradient skip, while its defined-gradient branch requires 220. Each case confirms rejection of internal family-zero plus defined gradient and preservation of the legitimate family-zero no-gradient skip.

Opcode 61130 has different declared dtype/rank checks. Its out-of-scope rejection is not treated as a defect or relaxed here. The real Owner `step_impl` to `entry` source relationship is retained; this diagnostic passes a recorded source-constructed mutable trial buffer to `entry` and does not execute outer rollback.

## Fixed original linked support and retained failure

The first actual 4,483-core-only experiment reached the updater and failed with an actual `KeyError: round_bf16`, then the controller's original success assertion failed. Its complete terminal, streams, report, traces, and 37-member ZIP remain under [first-4483-only-failure-v1](first-4483-only-failure-v1).

The fixed package already contains complete original HIA `round_f16` and `round_bf16` definitions in `rng03.hepta`. The explicit `linked-rng03` model profile binds that full module, manifest, builder and package profile, then adds those two original definitions to the source map. They have no further callees. The original 7,092-byte VM remains unchanged, with no Python numeric substitution or host intrinsic cut.

Core runtime population remains 4,483; the explicit linked model contains 4,485 definitions. Supporting package runtime/native qualification is not transferred. The original `original4483-only` default and its actual failure remain distinct.

## Six actual cases

| Case | Dtype | Rank | Outer seconds | Exit | ZIP bytes |
|---|---|---:|---:|---:|---:|
| 00 | Half | 5 | 22.058171 | 0 | 618619 |
| 01 | Half | 17 | 20.336433 | 0 | 644507 |
| 02 | Half | 64 | 26.915658 | 0 | 698195 |
| 03 | BFloat16 | 5 | 15.912561 | 0 | 614899 |
| 04 | BFloat16 | 17 | 18.888073 | 0 | 637752 |
| 05 | BFloat16 | 64 | 27.308657 | 0 | 697223 |

Each case used 90 CPU seconds, a 120-second worker alarm, a 150-second outer bound, 2 GiB address space, nice 19, and 20,000,000 VM steps per instance. All terminals record exit zero, both EOFs, child reaped, absent process group, no retry, and empty stderr. The address-space limit is not aggregate cgroup qualification.

There are 30 complete frame observations: public 220 success, old 229 refusal, new 229 success, internal family-zero refusal, and no-gradient success in every case. The 36 actual read-only predicate controls cover both source versions at one, INT64_MAX and 2^63 in each case. All original requests, responses, buffer endpoints, full traces, executed-source closures, input physical bindings and process streams are retained.

## Source and evidence identities

| Role | Bytes | SHA-256 |
|---|---:|---|
| CP151 parent | 15674964 | `ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2` |
| Isolated candidate | 15674964 | `6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd` |
| Original VM | 7092 | `35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c` |

[EXACT_ISOLATED_PATCH.json](EXACT_ISOLATED_PATCH.json) contains both complete changed bodies and the entire unchanged family guard. The complete source capsule retains both runtimes, all 4,483 before/after body identities, the full inverse, and 891 complete reverse-caller bodies. The latter are a dependency population, not an execution count. CP151's own exact preceding `te_empty_contiguous` inverse and original fixture report/controller are retained. No new resource admission is claimed for that earlier process.

[INSTALL_LEDGER.json](INSTALL_LEDGER.json) records every installable payload and its complete Git readback. All paths are isolated here; production source, registry, profile and workflows are not overwritten.

The [source index](complete-source-v1/transport/INDEX.json) records 25 ordered base64 parts. Verify each part and offset, decode and concatenate. The exact ZIP is 6431755 bytes, SHA-256 `add971e3aa9ce13180f9625ec9b4ff2154284e84ad49946183d4f13b6609fed8`; all 12 members and nested gzip streams were fully read with CRC/EOF and full content identities.

Each `linked-source-v2/actual-case-NN/CENSUS.json` records three parts, the exact ZIP, all 77 members, nested gzip decoded identities and original physical versions. All 462 case members were completely read. Case 03 has an additional index over the same canonical parts. Capturing these archives did not rerun models. Use an integer-preserving JSON reader for u64 words and nanosecond metadata; original JSON bytes are authoritative.

The first source-capture failure and actual 22-byte partial ZIP are retained. Full-stat equality failed; the historical differing field was not captured. The repair binds immutable physical fields while excluding access time, with a full four-edit inverse and distinct successful capture. The initial extra-LF materialization refusal and exact repair before model execution are also retained. The exact original source-proof gzip and its fully decoded proof are both saved.

## Remaining gates

Integration must apply the complete patch to an actual source package and propagate unit, manifest and profile identities while preserving original populations and limits. The changed image needs its own original full native build, complete machine inspection and actual Owner transaction/rollback evidence. Complete SGD contract admission still requires applicable independent reference obligations.

Global default qualification remains zero; explicit R53/current110 profiles retain the same two nonadditive qualified declarations. Original denominators remain 2590 / 688 / 17. This delivery adds zero qualified declarations.
