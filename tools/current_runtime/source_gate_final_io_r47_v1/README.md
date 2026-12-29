# Exact final SOURCE I/O scheduling

v6 preserves the original final proof dictionary, encoder, compressor, complete
decompression checks and original write/fsync/full-readback functions. Encoding
remains sequential. Two threads overlap original I/O with encoding; pending
payloads are bounded at 16 MiB and larger values write synchronously. All
writes join and the original put binding is restored before pins are used.
The byte bound is not a process-memory observation. The existing independent
candidate write pool grows from four to eight threads.

v7 retains every original SOURCE read/put call AST. It runs independent small
metadata writes in groups of 2, 3 and 2, then uses eight threads for independent
final reads. Each task retains the original stability/hash/byte assertions
and returns no full byte buffers. All reads join before the final index.

v6 retains all 369 preceding assertions and adds two; v7 retains all 371 and
adds two. Both complete control closures and reversible edit records are here.
The original 180-second / 2-GiB cgroup, runner, supervisor, Owner cache v3,
model callables and populations are unchanged. No new processes are added.

v6 controls pass six complete byte pairs and six failures. v7 controls pass
seven metadata byte pairs, 32 complete reads and four failures. Full actual
v6/v7 terminals are in the paired validation packages. v7 completes the
historical c6d8 view SOURCE gate; latest current110 qualification remains open.
