# Fixed projection-reuse actual reader binding

This package binds the unchanged 35,837-byte `820acc` reader to the real root registration for run **51859913686**, job **160332238280**, attempt **1**, push head **2934f8bbfbfd46d65e93dba85516043effb80f0a**. It is a source/metadata binding. No reader factory, reader, entry, Python, SOURCE, native experiment, Actions request, log request, artifact request or ref mutation was performed.

## API and capture

After independent source review and root's durable once/CLOSED registration, the new entry API is:

```js
Function(entryRaw)()(IO, H, rootCapturePin)
```

This API has **not been called**. The only accepted capture path is:

`continuation/actual_main4403_nll_projection_reuse_readback_v1/actual-run51859913686-job160332238280/capture/2934f8bbfbfd46d65e93dba85516043effb80f0a/160332238280/capture.json`

The caller must provide that later original capture's complete immutable blob SHA, byte count and SHA256. The input intentionally keeps `capture: null` and `actual_execution_claimed: false`. There is no invented capture pin or evidence body. The first entry guard rejects a missing or different capture before any IO read.

The registration has nine fields in `target`, six fields in `spec`, and a separate `workflow_name`. The entry binds these exact actual fields, plus the complete saved `observed_run_metadata` and `observed_job_metadata`. The saved queued status is immutable historical registration, not a requirement that the job remain queued at future read time. The unchanged reader requires the exact completed capture.

## Complete source relation

The pure reader has zero byte changes. The original canonical predecessor is `continuation/actual_main4403_nll_source_cold_readback_v1/read_capture.js`; no nonexistent `base` alias is needed.

The complete derivation retains the full before/after bound-input text and all eight changed JSON fields, and the full before/after entry text and all ten unique literal replacements. Whole forward and reverse transformations were checked directly. All other23 input fields remain equal, including frozen workflow7bac/W8f480, current projection-reuse source/batch/materializer/cold identities and all original checks.

The old registration's `execution`, `counts` and `capture_spec` fields are not present in this new root registration. The new entry uses its actual `spec`, `activation_publication`, workflow and READY descriptors. The unchanged reader still reads and checks every fixed W/QI/source/Batch authority and all original report predicates.

## Boundaries

All536 roles,209 priorities,25 required whole roles,16 phases,9 stages,65 tool processes,64 units, original14 limits,600/330/120-second bounds and both2MiB transport gates remain unchanged. The control-SOURCE8MiB transport is not imported. Whole-body/INDEX_ONLY/MISSING/INCOMPLETE and complete STOPPED/EOF/cleanup distinctions remain intact. Source identity is not object validation or native/numerical qualification.

The previous843628 NLL4403 target, older4400 target and separate control-SOURCE target remain unchanged.

The entry has one future `reader.read` callsite, no retry and no acquisition fallback. It does not persist a once ledger. Root must close the actual invocation durably before calling and must not retry after failure or lost runtime results. No old CLOSED entry is a replay target.

## Publication

`READY-bound-reader.json` lists the five new payload files plus the corrected six preparation files. Add the READY file's own returned pin to that list for the complete12-file preparation/binding placement. The already-root-owned registration is a required-existing pin, not a newly invented target. Every listed artifact is a complete immutable physical Git blob, not an unfetched logical hash.

Author direct static checks:217, against11 complete source records totaling297,799 bytes. These are source/metadata checks, not execution results. Independent source33 review is a separate artifact and does not require modifying these frozen pins.
