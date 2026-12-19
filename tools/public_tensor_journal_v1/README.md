# Tensor request journal

This module appends complete started and terminal request records to one private file. Each append preserves the prior physical file identity, writes only at the prior EOF, flushes and fsyncs the new bytes, and independently reads the complete new record. A prefix SHA-256 links every record to the exact preceding bytes. The resident writer state contains counters, a digest and at most one pending request; it does not retain a list of prior requests.

The independent reader consumes all bytes, verifies every chain link and state transition, and reconstructs the complete `complete_request_events` array used by the existing Tensor final report. An unfinished request stays `STARTED`. Failed writes, failed fsync, file replacement and changed physical identity poison the writer. A forked process cannot use the inherited writer.

The dedicated CPython workflow checks actual file writes, complete ordered replay, malformed records, partial writes, fsync failure, file replacement and hardlinks, abrupt child exit, and an actual fork. Its 32/128/512 request workloads measure actual write offsets and byte counts. They do not execute an HIA image or benchmark a numerical kernel.

The current public Tensor source integrates this component. Live progress is recorded in `runtime-state.json`, the complete immutable build/source admission is written once, and the original complete `runtime.json` is produced at termination. The independent public Tensor reader checks every append-log record against the complete final event array and original native frame streams. All original 52 native workflow steps remain.

The additional isolated Runtime fixture uses an explicit non-native Session and compares the final report byte for byte against the complete frozen original Runtime implementation. It also measures actual recurring file writes and checks that persistence failure prevents a new Session request. These fixtures do not qualify an HIA image; the full actual native workflow remains required.

Two additional Runtime fixtures raise an original initialization or close error together with cleanup errors. They require the same original exception object, complete cleanup notes, the failed terminal checkpoint, all existing request events and a closed request journal. An unknown native exit remains unknown after failed cleanup. The Runtime fixture now has eight groups; the ten original component groups are unchanged.
