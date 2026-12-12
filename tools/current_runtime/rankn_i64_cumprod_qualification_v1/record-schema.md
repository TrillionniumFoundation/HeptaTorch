# Complete record schema and pure replay API

## Modules

gate.py exposes counters(), batches(reference_rows), begin_geometry(run, first_reference_row, totals), execute_batch(state, run, reference_rows, totals), finish_geometry(state, run, totals), and protocol_controls(run, original_geometries, totals).

native.CapturedRun(wire, observe, binary, child_path, session=ReplaySession, persist=False) uses no native process and writes no files. It still reconstructs every original frame predicate, Owner observation, ordered event, and deterministic gzip-CAS digest. Supplying no session is the actual native path.

## Session interface

exchange(body) accepts the exact unframed HTORCH03 request and returns the exact unframed HTORSP03 response. The original transport wraps these bodies in HTOWNR01/HTOWNS01 16-byte headers. The session increments frames for every completed exchange.

owner() returns exactly pointer, length, bytes, and live. live is 1. The initial state may have pointer 0 and length 0; bytes must have exactly length bytes. Each later physical Memory decoder validates the full allocation and all accessed objects.

The session also supplies frames, binary_sha256, exit_code, poll(), close_input(), and finish(). Actual finish closes stdin, waits for exit 0, checks complete output/stderr EOF with no extra bytes, closes transport descriptors, and rereads the full ELF hash. Replay finish must prove all fixed recorded requests, responses, events, Owner calls, and EOF evidence were consumed; it must not create a child or merely trust the report.

## Per-child files

- transport/requests.frames.bin and responses.frames.bin: complete original framed streams.
- transport/transport.json: pid, frames, executable_sha256, rows with frame/pid/response_bytes/stdin_open, exit_code, and responses_before_stdin_eof.
- observations.json: original frame predicates, Owner observations, structural entries, rollback_bytes and readonly_bytes.
- events.json: the complete ordered observation schedule.
- owner-objects.json: map from raw Owner SHA256 to complete gzip object metadata.
- owners/<rawsha>.bin.gz: complete raw Owner bytes, gzip compression level 1 and mtime 0.

An owner event is {kind:"owner", label, frame, pointer, length, live, sha256, file}. An exchange event is {kind:"exchange", frame, request_bytes, response_bytes, request_sha256, response_sha256}. CAS metadata is {file, bytes, sha256, compressed_bytes, compressed_sha256}. The Owner list in observations.json is the same owner-event fields without kind.

## Whole-run files

actual.jsonl retains one output row per reference case in original order, with process name and complete observed snapshot/identities and Owner hashes. Input recipes are always reconstructed from the unchanged fixed cases and checked against the full independent reference stream, never inferred from this actual file.

native-processes.json binds every numerical geometry child and the separate protocol child, original exit, frame/Owner counts, and all six principal per-child files. owner-manifest.json enumerates all per-child Owner CAS objects. records.json binds the complete pre-report file census; the only subsequent files in the native directory are records.json and report.json. The complete H authority is retained in an independent directory and passed by explicit path to the reader. Complete source and reference proof, input before/after identity, and separate nondeterministic timing are stored alongside.

The deterministic report counts must equal the reader's replayed counts, including all 21,422 cases, 1,666 geometries plus one protocol child, 14,758 successful outputs, and 6,664 individual original IndexError refusals with ABI status 2. The separate protocol domain has 140 refusals, including eight late-failure transactions. Numerical and protocol totals remain distinct. The complete actual request must bind opcode 156 and the exact independent 1437 source/image; the predecessor's native results are not reused.
