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

The deterministic report counts must equal the reader's complete replay, including all82274 cases,1494 geometries,55382 successful outputs and26892 individual original refusals:20898 IndexError/status2 and5994 duplicate-axis RuntimeError/status2. There are1495 native children and151 separate protocol refusals; the8 late-failure transactions are included in that151, not added to it. Numerical and protocol totals remain distinct.

Each successful row additionally retains the actual mutation alias handle, shared output Storage/Version identities, the full output-after-fill snapshot and query, the unchanged input-after-fill snapshot, the surviving output's Owner after alias release, and the original input-after-output-release snapshot. All55382 results undergo the actual fixed fill9 and one Version increment, including zero-element outputs. Alias and result references are released separately. These added observations use the same original ordered Owner/exchange event and whole gzip-CAS transport; neither the raw transport schema nor any existing field/predicate is removed.
