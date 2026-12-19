# Tensor request journal

This module appends complete started and terminal request records to one private file. Each append preserves the prior physical file identity, writes only at the prior EOF, flushes and fsyncs the new bytes, and independently reads the complete new record. A prefix SHA-256 links every record to the exact preceding bytes. The resident writer state contains counters, a digest and at most one pending request; it does not retain a list of prior requests.

The independent reader consumes all bytes, verifies every chain link and state transition, and reconstructs the complete `complete_request_events` array used by the existing Tensor final report. An unfinished request stays `STARTED`. Failed writes, failed fsync, file replacement and changed physical identity poison the writer. A forked process cannot use the inherited writer.

The dedicated CPython workflow checks actual file writes, complete ordered replay, malformed records, partial writes, fsync failure, file replacement and hardlinks, abrupt child exit, and an actual fork. Its 32/128/512 request workloads measure actual write offsets and byte counts. They do not execute an HIA image or benchmark a numerical kernel.

This first publication is an independent journal component. The current public Tensor runtime has not yet been changed to use it. Integration will preserve the complete terminal `runtime.json` format while moving live state into a small separate status file and storing immutable build/source admission once. Original Session wire journals, numerical HIA, Owner behavior, error outcomes and native qualification gates remain the integration inputs.
