# Own-child memory syscall trace (source-only candidate)

No ptrace session, native fault experiment or allocation-phase qualification has
been executed for this candidate. Work is paused at the explicit source-only
boundary. Syntax validation, if recorded separately, is not runtime validation.

The Linux x86-64 API takes the underlying existing OwnerSession:
`OwnChildMemoryTrace(run.session.session, directory, expected_elf_sha256=...)`.
Its `mark(label, request_sha256)` argument is the full lowercase SHA256
of the exact request bytes, not the bytes themselves. It attaches only to the
calling Python process's direct, single-threaded live HIA child after verifying
PID/start time, PPID, executable and the original next-read Owner boundary.

During the context exactly one tracer thread owns ptrace and waitpid. The
temporary session poll proxy never interprets ptrace stops as native exits.
Only after confirmed detach does it restore the original poll. The caller must
then execute the unchanged original finish, stdin EOF, actual zero exit,
stderr/stdout EOF and all complete Owner/numerical/transaction predicates.

Every mmap/mremap/munmap entry and exit retains kernel syscall information,
arguments/results, RIP/RSP, complete maps and bounded stack/mapping samples.
At munmap entry a fully readable target extent up to the explicit 2MiB limit
is copied in full before the kernel unmaps it, SHA-bound and read back.
Larger or unreadable targets are explicitly uncaptured; the caller must reject
them whenever a complete trial snapshot is required. The unique snapshot
budget fails explicitly, never truncates. Kernel ENOMEM is recorded directly.

This module never writes registers, syscall arguments or child memory. It
cannot establish successful cloning, the first/second leaf boundary, or an Add
Hold failure by itself. A separate gate must decode the actual complete trial,
validate its original eight tables and roles, associate the exact request and
trial with the failed growth call, require whole Owner rollback, restore the
observed original RLIMIT tuple and run the identical request successfully.

Do not infer RLIMIT_AS hard limits from the 64MiB Owner decoding cap. If used in
a later authorized experiment, preserve the actual old tuple including an
unlimited hard limit. An unavailable ptrace capability or interrupted tracer is
a real blocking failure; no fallback may synthesize an OOM or successful trace.

The candidate uses PTRACE_SEIZE, INTERRUPT, SYSCALL, GET_SYSCALL_INFO and DETACH;
it uses no POKE or SET operation and does not follow another process.
Kernel interface references:
https://man7.org/linux/man-pages/man2/ptrace.2.html
https://man7.org/linux/man-pages/man2/waitpid.2.html
