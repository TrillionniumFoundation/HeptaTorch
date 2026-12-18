# Independent family trace readback

The reader consumes a complete detached hardware-observer session. It does not
import the server, trust its PASS summary as proof, execute the native runtime,
or replace the original parent's process handling.

## Call contract

Import the complete byte-pinned reader source through the caller's normal
binding mechanism. Its only verification entry point is:

```python
verify_session(
    directory,
    bind,
    expected_source_coverage,
    expected_frames=None,
    original_directory=None,
)
```

- `directory` is the canonical absolute physical directory containing the final
  session report, both whole JSONL streams, and every frame/trial byte file.
- `bind(Path) -> bytes` must bind every complete file. The reader also physically
  reads each file through EOF, rejects links and unstable files, and rereads all
  inputs before returning. Its own complete source is bound too.
- `expected_source_coverage` is exactly `{bytes, sha256}` for the compact,
  sorted-key, newline-terminated JSON encoding of a fresh
  `family_source.verify(repository, build_directory, bind)` result. Use the same
  exact source, Owner and ELF as the observer. Do not substitute the saved H
  acceptance report, which contains additional execution fields.
- `original_directory` is optional for an in-place read. For a copied session,
  supply the original absolute directory from the authenticated observer
  acknowledgement. The reader accepts only that exact original prefix and
  exact frame/trial relative paths. It does not rewrite the saved report.
- `expected_frames` is the independently captured ordered population described
  below. Omitting it deliberately produces only a session-internal readback
  conclusion, not a joined original-frame conclusion.

Every expected frame must contain exactly these fields:

```python
{
    "index": frame_index,       # Contiguous, starting at 1.
    "pid": original_native_pid,
    "request_bytes": full_original_request,
    "response_bytes": full_original_response,
    "pre_family": full_uint64_pre_family,
    "post_family": full_uint64_post_family,
    "pre_owner_sha256": sha256_of_the_complete_pre_owner_bytes,
    "post_owner_sha256": sha256_of_the_complete_post_owner_bytes,
}
```

The two transport values must be actual `bytes`. Both Owner hashes must come
from the caller's complete independent Owner capture/readback. The empty Owner
has the SHA256 of empty bytes and family zero.

## What a successful joined result means

With all expected frames supplied, the status is
`PASS_INDEPENDENT_ORIGINAL_FRAME_FAMILY_TRACE_READBACK`. The caller must require
this exact status and `full_original_frames_joined is True` before using the
runtime family conclusion.

The reader reconstructs the full stream of SEIZE, INTERRUPT, debug-register
reads/writes, hardware stops, CONT and DETACH calls. Every event's
`ptrace_calls_through` must point to the exact consumed call position. Unknown,
extra, omitted or failed operations reject. Every call and event must be
consumed exactly through EOF.

It independently reconstructs each trial, including discarded allocation
retries. It checks the actual entry/return machine addresses, the complete
64-byte argument block, actual request-memory bytes, aligned eight-byte family
address, initial family, every hardware-observed write, normal return, and
complete debug-register restoration. A transient family change followed by
restoration is a failure.

The original opcode/envelope and complete response are parsed again. Invalid
envelopes must have no entry; successful valid frames must have a complete
entry. The physical file census must exactly equal the report, stream and
frame/trial files actually consumed. Path relocation cannot introduce a file
outside the one authenticated prefix.

## Scope that remains with the caller

The reader retains `original_native_exit_verified=False`. The observer detaches
before the original `finish()`; that original parent's authoritative exit,
EOF and original population checks remain separate mandatory gates.

The caller must authenticate the observer/server source and acknowledgement,
bind the original transport/parent code, recompute the complete source and ABI
coverage, and verify that every required original session/frame was captured.
A session readback cannot establish that a caller omitted no entire session.

The global static indirect-address theorem remains unproved. The result
expressly leaves `global_static_family_noninterference_proved=False`,
`original35_qualified=False`, and `full_pytorch_rewrite_complete=False`.
Only the complete observed trials receive the runtime family conclusion.

Without `expected_frames`, the status is
`PASS_COMPLETE_FAMILY_TRACE_SESSION_READBACK` and
`full_original_frames_joined=False`. This weaker status must not satisfy an
original-resource family gate.

Any exception rejects the session. Keep the original failed report and raw
streams intact. Do not turn a partial or failed session into a successful
population by dropping frames, trials, events, calls or files.
