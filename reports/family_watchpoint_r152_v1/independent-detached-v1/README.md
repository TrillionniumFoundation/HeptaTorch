# Independent detached-trace evidence

This archive preserves the **failed first mechanical lifecycle control**,
job **1a288828d91-774e-4d7e**. It completed and detached its four-frame hardware
session, then failed its assumption that frame 3 must retry. The actual retry
occurred in frame 2. The original lifecycle remains **FAIL_PRESERVED**, exit 1;
its original finish was not verified.

A separate H verifier recomputed the complete actual source/Owner/ELF coverage
and independently read the detached session. It executed no native program.
A local verifier then recovered every original byte and repeated the session
readback, exact prefix relocation, and 14 deliberate corruption checks.

| Item | Actual complete observation |
| --- | --- |
| Original frames | 4 |
| Native entry trials | 4 |
| Retries | 1 |
| Complete family writes | 56 |
| Ptrace calls consumed | 761 |
| Events consumed | 206 |
| Original archived files | 35 |
| Original archived file bytes | 4,539,776 |

Frame 1 has no entry. Frame 2 has two entries, with trial lengths 305,808 then
699,024 bytes. Frames 3 and 4 each have one 699,024-byte trial. Every complete
family word equals the original frame family. The reader checks the whole
ptrace sequence, event cursor, register snapshots, 64-byte actual ABI arguments,
actual entry request bytes, every write, normal return, and debug restoration.

The 14 controls must reject for their intended semantic reason: transient
family change, narrower watchpoint, omitted arming operation, wrong call cursor,
changed entry request, wrong return stack, omitted original frame, wrong whole
Owner hash, path escape, orphan file, truncated stream, wrong source binding,
false native-exit claim, and duplicate JSON key.

## Recover every original byte

The two complete transport records contain the entire 93,765-byte gzip.
The restoration program checks both chunks, their common version, the complete
gzip, the 6,058,049-byte decompressed capsule, and all35 original file hashes:

    python3 -I -S -B reports/family_watchpoint_r152_v1/independent-detached-v1/restore.py \
      --output /absolute/fresh/detached-observations

The restored session directory contains the report, event and ptrace streams,
frame bytes and every trial request-memory file. The driver-frames directory
contains all independent request/response and before/after Owner bytes.
Original config, RPC journal, failed server report, and complete source/ABI
coverage are preserved too. Restoration invokes neither native code nor Torch.

The exact consumer API is documented in
tools/current_runtime/family_watchpoint_r152_v1/READBACK.md. Copied sessions retain
the original absolute prefix recorded by the authenticated original session.

## Scope retained

This evidence verifies the detached observation mechanism. It does not convert
the failed lifecycle to PASS, verify its original native exit, qualify the full
original35 population, prove the global static indirect-address theorem, or
complete the PyTorch rewrite. Those fields remain false in the complete reports.
Future successful lifecycle controls and original resource populations require
their own full records.
