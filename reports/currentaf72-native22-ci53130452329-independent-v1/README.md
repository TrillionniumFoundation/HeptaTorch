# Strict CI v2: independent complete native22 and Owner evidence audit

This delivery audits the original successful run 53130452329, attempt 1, at head
d6eae11730caa5ac55408b122e021260395886a0. It does not start another native process,
compiler, linker, HIA model, Torch process, or CI run.

## Original identity

The original artifact is 122,500,140 bytes, SHA256
cbdd42908ad5382e1c92115a8d93dbcf515ce3fd4c4bb9c667b865b2a549f1f4.
The root census binds all 1,606 members and 405,405,907 decoded bytes.
The independent audit reread every member against that fixed census and then
rechecked every new local physical identity. Historical CI paths are mapped only
at the read-only I/O boundary. Historical inode/device/timestamps are never
substituted for the acquired local identities.

The exact source is af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129,
15,733,074 bytes. The complete image is
1d232f655e46de3d7d2a8afdab57995b21e96069adc3abe4e80c3a596b615855,
16,777,216 bytes. These facts do not transfer to 9c943e, 9f61, or 49ca21e7.

## Actual independent result

AUDIT_COMPLETE_ORIGINAL.v3.py passed in 14.080467844 seconds wall and
13.629590508 seconds CPU, under an independent evidence-reading budget of
60 CPU seconds, 90 wall seconds and 2 GiB address space. The original native
stage and all 14 runtime caps are unchanged.

The audit ran the original complete source checker, object inspector and
longest-path algorithm over all 64 actual objects. All 8,464 machine function
records and paths, 26,682 imported-call occurrences, the 472,512-byte required
stack and every byte of the reconstructed 64-object linker request agree with
the original complete proof. The actual 4,096-byte startup header, call
relocations and stack immediates were rejoined to the retained original startup
proof. The HIA startup model itself was not rerun in this audit.

The original native22 auditor, tensor reader, protocol parser and lifetime
algorithms were replayed unchanged on the original observations. All 22 actual
native processes, 642 complete request/response frames, 1,284 complete Owner
endpoints and 620 adjacent Owner state joins passed. All actual pipe bytes,
single waits, zero-byte EOF observations, close ordering, complete error rollback,
Storage/Version independence, unchanged input state and final eight-table
lifetime results were checked. The original fixed Torch reference contains
20 returns and two exceptions; all corresponding native outcomes were checked
without invoking Torch.

The supplementary original CI65 pure gates independently bind all 65 original
argv/executable/cwd/environment records and every compiler/linker input and
output byte. This remains read-only evidence verification.

## Resources and scope

The original four source/toolchain/native/machine stages retain 600 seconds and
4 GiB each. Native22 retains its 1,500-second worker and 1,800-second whole-stage
limit, 4 GiB service memory limit and nice 19. The audit checks the original
systemd/cgroup responses, process identities, CPU/memory observations, no
surviving descendants, exact terminal streams and unchanged input versions.
These are records of the original CI enforcement, not a claim that the present
local audit recreated that cgroup.

This is finite native public-where and complete observed Owner evidence.
Python scalar operands, where AD, universal Owner invariants, arbitrary malformed
descriptors, complete Core/full SOURCE, and full PyTorch compatibility remain
outside this result. The machine proof is a complete structural/call/stack
readback, not a universal proof of application semantics.

## Preserved failures and code relations

The initial audit source had one Python whitespace syntax error and did not
execute. Version 2 completed the original machine and native22 readers but then
failed in the new wrapper's resource section because baseline_processes is a
list of complete process records, not a list of integers. Version 3 reads the
PID fields and also validates the complete baseline PID/start/PGID/cgroup
records. Both old sources, the original failure report and visible actual
execution receipts remain in the carrier. Complete code inverses are provided.
No original CI record or original verifier algorithm was edited.

## Complete selected carrier

INDEX.json and transport/part-0000.json through part-0017.json reconstruct
COMPLETE_SELECTED_ORIGINALS_AND_AUDIT.zip exactly: 3,450,701 bytes, SHA256
50ed43b9d412af4e381013015574dbab2c70041e00952d2821e1260e24ff71c4.
All 707 selected members, 29,771,785 decoded bytes, passed whole CRC, SHA256,
Git-blob identity, raw DEFLATE EOF and full-carrier inverse checks. This includes
all 579 original native22 files, all 56 original preparation files and all
14 original machine files, plus the complete relevant original stage/control
records and independent success/failure evidence.

The original full 122,500,140-byte ZIP is separately retained and fully bound;
this selected carrier does not claim that the entire original ZIP has been
transported into Git.
