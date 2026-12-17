# Complete original-job-log hosted receiver

This is a separate JavaScript byte receiver for the fixed capture workflow at commit `00dc7b7c3e2762e63609ea9a47330b0dee85d7c3`. It accepts receiving run **50145359627**, attempt **1**, job **154628410219**, and workflow `.github/workflows/hia-complete-original-job-logs.yml`. The observed run was still queued when this source package was prepared. This package contains no actual received original logs and no inferred artifact identity.

The shared `tools/whole_payload_host_v2` files and their member allowlist remain unchanged. This namespace preserves the complete reviewed SHA256 and base64/zlib factories, twelve whole receiver helpers, the original record parser, and the entire byte-stream verification body. Its specialized decoder accepts exactly these three complete members in the original emission order:

| Member | Role |
| --- | --- |
| `complete-original-logs.json` | `complete-original-failed-job-log-manifest` |
| `native16/original-job.log` | `complete-original-failed-job-log` |
| `native8/original-job.log` | `complete-original-failed-job-log` |

All original chunks are 16,384 encoded characters except the final interval. The receiver checks every exact field, chunk index/count/offset, chunk-text SHA256, complete raw and compressed identity, base64 extent, DEFLATE EOF and Adler32. The combined encoded text for all three members must fit the original 2 MiB cap before any inflation. Each original log retains its 64 MiB bound and the two-log total retains 128 MiB. The manifest uses the unchanged reviewed codec's 256 MiB decode ceiling; it is still subject to the same combined encoded cap and each declared original API response's 8 MiB bound. No stream is truncated to fit a limit.

## Loading and reading complete inputs

`load.js` is a pure asynchronous function expression. The caller supplies `readText(path)`, which returns the entire exact UTF-8 source at each repository-relative path. The loader checks every frozen local and original source before evaluating any dependent code, replays the complete receiver and JSON-parser inverses, and compares the six whole capture snapshots to their actual fixed sources. Its own complete source identity must be bound by the caller's reviewed roster.

```js
const loadHost = new Function("return " + await readText(
  "tools/complete_original_job_logs_host_v1/load.js"))();
const host = await loadHost(readText, {verifyControls: true});
const actual = host.receive({
  captureContractRaw: await readText("tools/complete_original_job_logs_v1/source-contract.json"),
  log: completeOfficialReceivingJobLog,
  runRaw: completeOfficialAttemptSpecificRunJSON,
  jobsRaw: completeOfficialAttemptSpecificJobsJSON,
  artifactsRaw: completeOfficialRunArtifactsJSON
});
```

The three API inputs are original complete JSON text, not summaries, cached proofs or reconstructed metadata. Use the full attempt-specific jobs endpoint; the connector's step-summary wrapper omits required job fields. All API pages must contain the complete fixed population. The receiving run and job must both be completed successfully. Every original workflow step, source gate, complete-byte final receipt and upload finalizer remains mandatory. The receiver binds the actual finalized artifact to the official API but does **not** download or claim to read its ZIP.

The result contains `proof`, the complete original `official` input strings and raw record lines, `manifest.raw` and its lossless parsed value, and both complete original logs in `logs[].raw`. Log identities count UTF-8 bytes; `decoded_utf16_code_units` is explicitly separate. The strict UTF-8 decoder rejects malformed continuation, overlong, surrogate, out-of-range and truncated sequences. It preserves BOMs, NULs, newlines and valid Unicode without normalization or replacement.

`strict-json.js` is a whole-source derivative of the reviewed lossless JSON factory. It preserves finite decimal/exponent lexemes as `{exact_decimal: originalLexeme}` so `1.0` cannot satisfy a field requiring the original integer `1`. Unsafe integers retain the existing `exact_integer` representation. Every original JSON text is retained, so these parsed forms never replace or reserialize evidence.

## Hosted collection and durable saves

`host.collect(io, captureContractRaw)` uses four callbacks:

- `io.getAPI(url)` returns an entire original official API JSON string.
- `io.getJobLog(repository, job)` returns the entire official receiving job log.
- `io.save(relativePath, rawText)` performs an exclusive or immutable complete write and returns an opaque token.
- `io.readSaved(token)` returns the complete saved text for an independent byte comparison.

The collector first saves the complete before-run/jobs metadata. A queued, running or failed receiving job returns `HOLD_RECEIVING_JOB_NOT_SUCCESSFUL` without requesting its log or artifacts. On successful metadata it saves and reads back the complete official log **before** any subsequent metadata request. It then saves the full after-run/jobs and artifacts API, validates the receiver, and saves all three complete members and the host report. A later exception cannot turn a partial read into success. The callbacks have no authorization to modify Git refs.

## Original metadata scope

The complete manifest embeds the parsed **before** run/job objects for both original failed jobs. Every identity and every original step outcome is compared to the fixed capture contract, including native16 step 13 and native8 step 12 remaining failures.

The manifest records byte identities for the original run/job **before and after** JSON files. It does not transmit those original JSON files as independent byte streams. The host therefore preserves both facts:

- The complete before objects are received inside the authenticated manifest.
- The original before/after API file bytes, and the after parsed objects, have not been received.

The capture's HTTP receipts and before/after source-binding assertion are retained as original producer records. They are not relabeled as independent host reads of the unreceived API bodies. Separately, the collector saves its own before/after **receiving** API bytes; these are different files.

## Source controls and scope

The finite hosted controls accept two synthetic complete upload branches and reject 70 malformed envelopes. They also verify 14 strict UTF-8 positive cases and reject 20 malformed UTF-8/UTF-16 cases. Four additional collector controls cover queued HOLD, a complete synthetic collection, retaining the full log across a later metadata error, and refusing an altered saved-body readback. The synthetic stream generator is explicit in `fixture.js`; its artifact and metadata are never presented as real GitHub results.

The full source ledger preserves the complete original receiver and all eight forward/position/global inverses, twelve unchanged helper bodies, and the two complete JSON-factory edits. The dependency factories and all six capture sources are retained in full. The source-control results contain no Python, native, compiler, Torch, original workflow rerun, application qualification, or full-PyTorch acceptance claim.
