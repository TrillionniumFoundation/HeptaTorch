# Fixed original1071 window 12 SOURCE preparation

This package prepares the unchanged original receiver for window 12 of run 50555634386. It does not authorize or execute a receiver. The actual W11 parent is still null, and W12 remains queued in the single fresh official snapshot.

## Complete official observation

The three authorized requests read the complete run, jobs and artifacts metadata once. There were 17 jobs and 14 artifacts, with no additional pages. W12–15 remain queued with empty step lists and no matching window artifact. All three raw API strings and all three complete tool responses were byte-for-byte equal to the already saved W11 snapshots; their existing immutable objects are reused. The fixed windows12–15 SOURCE table and source gate were not changed. The full observation is official-observation.json.

W12 job is 155998394797. Fixed producer head is a7453c6b8938297a9565c2a8e888c967635c18e2, workflow 460868530, attempt 1. The queued metadata is not an actual-success admission.

## Minimal unchanged-loader input

loader-input.json is exactly 1,194 bytes. It keeps the original loader, profile, source pins, budgets and official snapshot pins. The complete two-edit forward and inverse derivation from the final W11 source template is in source-preparation.json: window 11 becomes 12, and the complete prior-index map becomes an empty object.

Window 12 receives original parts 1034–1036, totaling 2,025,000 raw bytes. It finishes no whole file, so the original executor requires no prior indexes for this window. The template has prior_part_receipt_pins={}, log=null and no execution_start property.

File 843 spans windows 11, 12 and 13. The real W11 indexes 1032–1033 must be preserved separately for W13; they must not be inserted as W12 prior inputs. W12 will contribute indexes 1034–1036 only after an actual authorized receive. W13 will require all five indexes 1032–1036. These future W12 outputs are not fabricated here.

## SOURCE entry and replay

Evaluate prepare.js as an async function and call:

    prepareMain3908Window12Source(sourceInput, readBlobRaw)

The callback returns the complete raw string for the exact Git/bytes/SHA256 pin. The entry checks the existing full Plan and fixed table, all original budgets, the exact future template and the original executor's pending interface. It does not call the original loader or original Plan admission, decode a stream or read a payload.

For complete reproducibility, evaluate replay.js and call:

    replayMain3908Window12Source(replayInput, readBlobRaw)

The fixed replay whitelist contains 24 unique complete SOURCE and official-metadata objects. The fresh replay read all 24 from Git, totaling 2,648,253 bytes, and reproduced the entire 46,051-byte preparation result and 1,194-byte template. It passed 71 source checks and 104 replay checks. Its full 12,565-byte output is fresh-source-replay.json.

The only small NON_NATIVE controls cover the null-parent HOLD and two invalid pre-read inputs. They performed zero callback reads. The successful real-parent branch has not been executed.

## Pure late binding after Root publishes W11

parent-binding-input.json currently has W11_parent=null. Evaluating bind-parent.js and calling the following returns HOLD without reading anything:

    bindMain3908Window12PublishedParent(parentInput, readBlobRaw)

After Root supplies the real published W11 result, construct a separate input by replacing only W11_parent with:

    {
      publication: "<actual W11 receipt publication commit>",
      complete_terminal: {blob_sha: "<40 hex>", bytes: <complete bytes>, sha256: "<64 hex>"}
    }

The binder reads only complete pinned SOURCE and saved metadata. It joins the real W11 terminal, START, complete Window result, both whole-file receipts and the two outgoing indexes to the unchanged Plan. Physical integers use the strict lossless JSON reader. The original executor's pure bare() function reconstructs its input identity; neither runWindow nor the original loader is called. Original log and canonical part-body identities are checked as metadata without reading those bodies.

A successful late binding retains the complete original W12 loader template byte-for-byte, returns the two W11 index pins explicitly for W13, and keeps W12 producer qualification, actual log, GO and START pending. It cannot substitute W11 success for W12 success.

The W11 SOURCE publication is 67a7a9a44b2007842eb7918163a80de9302f6643. It is not an actual W11 receipt. The original W10 interruption remains UNKNOWN and is not reclassified by this package.

## Execution boundary

This package made zero original job-log API calls, original-log or canonical-part-body reads, codec calls, actual GO/START creations, native/Torch executions or ref writes. It does not modify any original receiver source or budget. Only Root may separately qualify the later official W12 success, save the original log once, create the exact source-bound authorization/START and invoke an actual receiver. The current pending input identity must not be called the identity of that future actual input.
