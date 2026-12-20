# Fixed1071 window 9 — unchanged receiver, SOURCE preparation only

Status: complete pending-source preparation verified; actual W8 carry, W9 original log/artifact tuple and START remain missing. Official job 155998393490 is successful in the saved metadata snapshot. That status does not receive any payload or satisfy actual reader admission.

## Exact original tuple

- Repository: TrillionniumFoundation/HeptaTorch
- Run 50555634386, job 155998393490, attempt 1, window 9.
- Original head: a7453c6b8938297a9565c2a8e888c967635c18e2.
- Unchanged loader: 62cd382bc8ecc14f78ff9cefc76409fb210bf909.
- Unchanged complete host profile: a636b0411235bbf580bd80773c77b1f3bfa35af4.
- All twelve original host sources and all eight complete plan metadata inputs remain byte-identical.

## Exact planned work — none received here

| Item | Fixed plan |
| --- | --- |
| New parts | 32, ordinals 960–991 |
| New raw bytes | 16,502,464 |
| Required W8 carry | 15 parts, ordinals 945–959, 10,125,000 bytes |
| Whole files finishing in W9 | 9, ordinals 831–839, 26,627,464 bytes |
| Outgoing unfinished parts | None |

The nine complete planned originals are the two 13,179,663-byte private before/after reports, complete-source-gate.json, request-intent.json, runner.json, the empty runner.stderr, runner.stdout, the reference-step-word report and restored report. Their full original paths, identities, seven physical integer fields and every part interval are retained in source-plan.json using the unchanged strict lossless parser. No private report body or any of these raw parts was read.

## Input and implementation boundary

The future input is derived from the published W8 pending template by two complete reversible edits: select window 9, and replace the W8 template's two old carry pins with an empty unresolved map. All four future official input pins stay null. The exact fifteen required W8 ordinals are separately recorded in the plan, and no receipt is invented.

The new prepare.js only calls the unchanged loader with execute_actual_window_bytes=false and join_complete_saved_collection=false. It restricts all reads to the declared complete source, plan and already saved run/jobs metadata pins. State writes throw. It cannot read an actual window log or raw payload through this interface. Two further reversible edits serialize this wrapper's source GETs, preserving a deterministic complete read/check ledger and at most one remote source response in flight; original loader/receiver/publisher source is unchanged.

Author preparation read 27 exact immutable source/metadata objects / 5,353,080 bytes. All 102 wrapper source checks and the unchanged 18,443 plan checks passed. Fresh source replay reproduced the entire 1,351,640-byte output byte-for-byte: SHA256 69c174a86eb555613a766e645e284a84caa744692ec7b58f224094d195bd9c7a. Complete output is two contiguous pieces, each <=900,000 bytes; the whole logical blob was not created. First wrapper/ledger/output history and both complete source inverses are retained.

Entry: replayMain3908Window9PendingSource(packet, readBlobRawString), from replay.js and replay-input.json. The callback reads exact immutable Git blob strings. This entry invokes only pending-source preparation; it does not acquire a live job log, create START, inflate payload, execute native/Torch, or mutate refs.

## Required subsequent actual binding by Root

After actual W8 completes, independently verify its full terminal and every part-index receipt for ordinals 945–959 against the source plan. Bind the exact complete W9 run/jobs/artifacts/log identities, then freeze and fully read back a source-bound START before any explicitly authorized call to the unchanged executor. This SOURCE package does not supply an activation path and must not be treated as any received W8/W9 bytes.

The original 675,000-byte raw part, 900,000-character base64, 16,384-character chunk, 1 MiB stream, 4 MiB entire-window encoded, 64 MiB reference and 256-file limits remain unchanged. The old global bounds and historical failures are not reclassified.

The message-level W8 Ready locator had 41 characters. The actual published PREPARED.json was found by the fixed commit and verified as 7e28f06ada606b14cfbfd5a9e0bcc86f2851cfec, 9,573 bytes. The initial 422 response and exact correction are preserved; no underlying source or actual data changed.
