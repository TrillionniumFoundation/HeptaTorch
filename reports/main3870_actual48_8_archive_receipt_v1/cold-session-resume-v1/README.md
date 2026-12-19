# Fixed wide3870 cold-session recovery

This additive adapter resumes the reviewed predecode boundary after a runtime replacement. The original attempt stopped while reading a whole log. Its complete frozen record has zero receiver calls, zero callbacks, eight READ operations and no actual output create.

The predecessor wrapper dd3273d6b1c6c4671daab89f8b79d747a9ee18ab and original 5fdb entry / baf82 executor / ff6 input remain byte-for-byte unchanged. The prior resume never received GO and never ran. No archived stream was decoded while preparing this source package.

## Exact API and activation

Load inputs.json as packet and compile cold-session.js to obtain:

    resumeMain3870Original840ColdSession(
      packet, readInputRaw, io, session, mode, authorization, U
    )

The activation string is ROOT_REVIEWED_FIXED840_COLD_SESSION_RESUME_V1. Only root review/publication followed by a separate explicit GO permits the actual call. The source package does not itself authorize execution.

readInputRaw(blobSHA) returns the complete immutable raw string for one of thirteen fixed source/log inputs. A previously whole-verified input cache may supply it. Every complete bytes/SHA is checked again before the original wrapper is called.

io.readBlobRaw(blobSHA) and io.createBlobUTF8(raw) are real remote whole-read/create interfaces. They must not substitute an input cache for output readback. The unchanged wrapper/executor enforce this distinction for output blobs.

session.load/store are synchronous. session.progress is optional. No external message or Git IO is performed by a decoder callback.

## Frozen predecessor view and new guard

OLD START and capture-state are supplied only as deep-frozen read-only views of the complete 22ff failure. The actual OLD namespace must be absent and all writes to it are rejected. The previously unstarted predecode-resume namespace must also remain absent.

All new guards, the unchanged executor START and capture state map to the distinct wide3870-original840-cold-resume-v1 session prefix. The cold adapter first captures its own START and expected Git SHA, creates it once, and remotely reads its complete raw bytes back. The unchanged executor additionally persists its original-format START before invoking the decoder.

The unmodified predecessor wrapper contains legacy old_guard_preserved fields. Under this adapter they describe the immutable snapshot view only. They do not establish a surviving live guard. Both the cold START and cold terminal explicitly identify the view as a frozen predecessor snapshot.

## Failure and continuation

The fixed original thirteen inputs are verified before delegation. A source/input/START-storage failure cannot silently re-enter the new guard. An unknown create result remains captured with the exact intended raw bytes and Git SHA; only a read-only probe is permitted, never a blind create retry.

Once a complete receiver result exists, the sole continuation mode is persist-captured-only. It requires that same cold session's complete captured result and durable cold START. It cannot decode again. A runtime replacement that loses the new captured state requires a new explicit root decision.

Original receiving-run failure and window-2 finalization failure remain in the complete evidence. Original limits, decoder, source identity, payload bytes and semantic HOLD are unchanged. Source review does not establish receipt or numerical qualification.
