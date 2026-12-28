# FP8 repeat-model failures and lexical diagnostics

This archive preserves repeat V8 and V9 as incomplete runs. V8 exited 1 before the four reference cases after an unstable marshal encoding identity check. V9 passed the corrected code-identity controls, completed cases 1386 and 1584 (74 cumulative negative controls, four helper mutants), and exited with signal 9. Its actual wait4 CPU was 29.550573 seconds user plus 0.478041 seconds system; maxrss was 253552 Linux KiB. The original CPU limit was 30 seconds, address-space limit 1 GiB, and wall alarm 90 seconds. These are POSIX limits, not cgroup MemoryMax.

Original raw JSON, nanosecond integers, controller text, complete argv, PTY byte streams and both observer records are retained. The original V3 diagnostic termination also remains as observed, without an inferred cause. Two complete successful lexical/helper diagnostic reports are losslessly compressed. Neither report supplies the missing complete repeat qualification.

Use CPython 3.12.3, the recorded desktop interpreter, because this strict reader reproduces all original code-object fields including compiler bytecode and position tables. It rejects a different compiler version rather than treating different bytecode as equivalent.

Run `python3 -I -S -B VERIFY.py` for offline member/hash, complete inverse, exact original code metadata, diagnostic population and failure-record verification. The reader executes Python metadata-verification helpers only; it does not execute HIA instructions, the Owner model, SOURCE, compiler or native. An optional `--output <fresh-directory>` writes its report outside the frozen package.

The earlier first-backward Owner V6 and protocol V4 success remain independently published at commit 9cba4c999aa90cf1fe3a8eb5b61885cc6b5dc077. This archive does not expand their scope. The target repeat population remains four original cases, eight repeat calls, 130 negative controls, four helper mutants, 32 rollback states and six rollback mutants. SOURCE/cold/native qualification remains pending.
