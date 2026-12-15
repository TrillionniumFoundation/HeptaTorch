# Full original F64 execution with one retained historical control conflict

The complete original run-v3 executed all 1175 sessions using the same 2019 HIA
source `0fe1797f...` and ELF `babf7da5...`. Its original report is 6736483 bytes,
with SHA256 `83f1c181c02821a1d1730712e10699021171e6b7c2a414375ad347c9fdee1749`.
The original status remains FAIL, with failures exactly `[packet-controls]`.
There are 55508 actual frames and 391712 assertions. The other 1174 sessions
completed successfully; this is not a complete original-gate qualification.

The unchanged full Torch reference ran in 70.3450319529511 seconds under the
original 300-second limit and exited 0 with complete stdout/stderr EOF. Before
that run, the independent complete pre-read verified all 17482 private physical
entities against run-v2's original inventory and all 12567 original installed
snapshot members. This pre-read took 131.2958646020852 seconds. It was a phase
of the same durable job before exec of the unchanged driver, not a separately
invented subprocess exit.

All 117 current build artifacts, every required ancestor, the complete source
proof, all 17482 private files and all 47 producer files were reread unchanged
after the full original execution. The durable job `1a279c8e078-10ced-1d769`
terminated with exit 1, complete durable streams, and no outer timeout.

A separate read-only diagnostic consumed the complete original 22-frame failed
session and confirmed that the literal Half constructor and direct-view request
both actually returned status 0; the original control expected 7. It retained the
entire original request/response bytes. The original control stopped at dtype 5,
so this does not claim an actual dtype 6 control observation. Neither Torch nor
native execution was launched by that raw diagnostic.

The independent candidate will require fresh real observations of both dtypes,
a fresh complete nineteen-control session, and the complete original 1175-session
physical replay. The original failed record stays unchanged. No automatic
backward or full-PyTorch coverage is claimed by this rank <= 4, no-AD scope.
