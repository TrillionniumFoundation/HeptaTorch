# Saved-copy pair boundaries and complete development history

This package proves selected descriptor/slot pair equations across the complete
saved-result copy loops in the frozen NG3951 source. It includes all Primary
development attempts, complete input bytes, actual process streams and terminals,
and every complete or partially produced control artifact.

The three selected paths are:

| Function | Proven boundary | Copy source |
| --- | --- | --- |
| unpack_saved | Normal nonzero return | Saved descriptor offset 64 |
| dist_saved_mask | Normal nonzero return | Saved descriptor offset 128 |
| native_softmin_saved_result_unpack | Immediately before record(state, node, 84, origin, 0) | Saved descriptor offset 128 |

The softmin result stops before the actual record call. No preservation through
that call, or through its later forward operation, is inferred.

## Checked equations

The source checker binds the actual exported callees and complete typed function
bodies. Each successful prefix writes eight complete words: descriptor fields
16, 216, 224 and 232, and the same selected family-1 row fields 16, 24, 32 and 40.
Descriptor 216 and row 16 receive the same captured storage handle; descriptor
224 and row 24 receive the same captured version handle.

The actual constructor rank argument is read from the saved metadata. A separate
complete return-dependency analysis covers six functions and establishes that a
normal nonzero result from either selected constructor implies rank 0 through 4.
It does not assume that every u64 rank is small. An exploratory direct analysis
of public_f64_empty_descriptor reached the unchanged 12,000-step projector limit;
that attempt and its failure remain in this archive. No direct high-rank theorem
for that separate function is claimed.

The complete loop partition checks the actual comparison, entry index, unit
increment, forwarded arguments, source offset and destination. For each admitted
rank 0 through 4, each complete 8-byte store is within descriptor offsets
[128,160), disjoint from protected descriptor words 40, 192, 216, 224 and 240.
The result retains constructor and retain-call frames, stable saved metadata,
valid nonwrapping owner geometry, and descriptor/slot separation as explicit
conditions. A copied word is never treated as a partial word.

## Actual results

The final Primary process completed in 82.823 seconds with exit 0, empty stderr
and complete stdout/stderr EOF. Its proof covers all 15 rank projections across
the three selected loops, six high-rank return functions, and all 16 specified
complete-source controls. All 49 registered input files retained their bytes,
modes and physical identities during that run.

The full main proof is 14,319,599 bytes:

    2e3d105c12e082b435a4cf39d51ffd85fbe3a8dfe4d9c05a75a3cdca6894c666

The full path-independent control report is 19,445 bytes:

    35afd8d93a842482395b93c56657554f1b20da1d02ec63c05a3d1de07d5d8de0

The original raw control report, including every traceback, is separately
retained: 44,730 bytes, SHA-256
06cad93d7e9103a6424336f3a6f02563b16312b2d8f302beac5ce284edbf1a35.
A replay checks its complete bytes using only one explicit fixed path-prefix
substitution. Different physical paths and raw reports are not labeled identical.

Each control rebuilds the entire changed compilation unit together with all 30
other original units. The whole changed function passes type validation and every
call is linked before semantic rejection is evaluated. Complete original/changed
bodies, the changed unit and manifest, whole type proof, full call ledger, raw
traceback and semantic observation are retained. Controls cover destination
overlap, copy width and step, off-by-one guards, nonzero initial index, wrong
constructor rank, wrong source offset or write primitive, a descriptor clear,
changed record kind, and an incorrect high-rank return.

## Complete history, including failures

The archive preserves the initial complete source discovery; the independent
rank exploration; both failed theorem iterations; the successful theorem-only
run; the first complete-control attempt terminated by SIGKILL; and the corrected
complete-control run. The killed attempt recorded exit -9 after 61.678 seconds
and did not hit its 300-second timeout. Its seven completed controls and partially
produced next case remain as observed. It is not counted as a pass.

The later control driver releases completed linkage maps between cases. It does
not change projector budgets, native code or semantic checks. Both complete
executed source versions and both process records are retained.

All 335 input registrations across the seven historical ledgers resolve to
complete archived bytes with the recorded mode. When a later development edit
replaced an original pathname, the registration is resolved to its preserved
executed-source copy. Recovery creates new physical records; it does not recreate
old inodes or rewrite old ledgers.

The original projector source and the four exact inverse edits are also
preserved. The reader checks that the currently used cutpoint extension reverses
exactly to that source. Projector limits remain 200,000 states and 12,000 steps.
The separate source33 GuardVM limits remain unchanged.

Independent H executions and their distinct physical records are preserved in
their own publication packets. Their three executed Python sources differ from
the Primary versions by one final line feed. Main-proof and semantic-control byte
equality does not assert complete Python source identity across those runs.
This packet seals the entire original Primary history and can independently
reproduce it from its exact executed source.

## Restore and reproduce

From a repository checkout:

    python3 -I -S -B tools/current_runtime/successor_admission/saved_copy_pair_boundaries_ng3951_v1/verify.py --output /absolute/new/saved-copy-review --replay

The output directory must not already exist. The reader verifies every complete
encoded piece, one CRC64 XZ stream with one EOF, every complete archived original,
all 335 registered inputs, exact source copies, and the projector inverse. With
--replay it executes the restored final driver under the existing 300-second
budget, retains all streams and terminals, and compares the full proof, full
semantic control report and full raw path mapping. Without that option it performs
complete custody restoration only.

The archive retains two unused older pair-checker modules because the original
49-file ledger included them. The saved-copy driver does not invoke those modules;
the separate repaired descriptor/slot publication remains authoritative for its
own selected paths.

## Remaining qualification

This is a conditional source proof, with explicit failure and post-call limits.
It does not prove global owner induction, nonwrapping allocation bounds, every
writer's effect frame, source33 admission, post-record preservation, complete
failure rollback, or any new native numerical result. The frozen 31 native units,
projected runtime, aggregate and compiler are unchanged. The default runtime is
not promoted by this packet.

