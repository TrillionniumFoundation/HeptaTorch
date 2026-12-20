# Fixed Actions queue diagnosis — complete read-only evidence

Scope: TrillionniumFoundation/HeptaTorch, eight fixed runs. The original REST responses and exact run-head workflows are preserved. This is a sequence of metadata observations, not an atomic live snapshot. Every UTC timestamp below is returned by GitHub; no current clock or queue age is inferred.

## Main finding

The available evidence does not identify one underlying cause for every long wait. It does identify real branch-scoped workflow concurrency and matrix limits, plus queued jobs that have no assigned runner and no steps. The metadata does not expose the account-wide capacity, usage restriction, billing state, or scheduler reason needed to distinguish those possible causes.

| Fixed scope | Observed state | Confirmed configuration and implication |
| --- | --- | --- |
| 50555634386, windows 8–15 | W8 and W9 completed successfully; W10–15 queued | `deliver` needs the successful prepare job and has `max-parallel: 2`. At this snapshot no sibling is running; the configuration cap alone does not explain continued unassigned jobs. |
| 50603748434 / 446 / 454, Original35 | All three jobs queued, runner 0, no steps | All exact workflows active, `ubuntu-24.04`, no workflow/job concurrency, no `needs`, no environment declaration. Source or numerical failure has not occurred in these jobs. |
| 50606837771, warning-source | Run pending, zero jobs | Same branch group as earlier 50595913317, whose two jobs are still queued. Intermediate 50599573136 is cancelled. The configuration and history support a concurrency-admission wait; explicit server reason is not available. |
| 50606837752, repair-source | Run still says pending; its job is queued | Earlier same-group 50590864005 succeeded at 09:43:29Z. New job has that same started_at but runner 0 and zero steps; the run pending value predates that job. |
| 50606837774, Sub main3908 frontend | Job queued, runner 0, no steps | Earlier same-group 50590863971 failed at 10:02:45Z; the successor's queued update and job started_at are 10:02:45Z. Prior concurrency waiting and present runner waiting are different states. |
| 50582945112, Tensor receipt | Window 0 completed successfully, window 1 queued | `max-parallel: 1`; window 0 is complete, so no currently occupied matrix slot is demonstrated. |

New terminal facts, without any body receipt:

- W8, job 155998393470: success, 2026-12-20T09:21:20Z–09:21:33Z.
- W9, job 155998393490: success, 2026-12-20T09:33:10Z–09:33:29Z.
- Tensor window 0, job 156079903492: success, 2026-12-20T08:45:11Z–08:45:35Z.

The same immutable workflow heads have succeeded on `ubuntu-24.04`; changing that label is not supported as a queue fix. Run-level `updated_at` and queued-job `started_at` must not be interpreted as actual process execution. The full job records retain their original values.

## Concurrency evidence

All three Sub workflows use branch-scoped groups and `cancel-in-progress: false`. Current and predecessor workflow source text has the same group expression. Intermediate runs are officially cancelled at later pushes; annotations identifying the cancellation actor or reason were not accessible. This pattern matches GitHub's documented default single-pending replacement behavior, but the report does not invent an explicit cancellation reason.

The complete repository in-progress collection at its request time contains three other workflows, with three running jobs. This is repository-local visibility, not organization/account-wide runner usage. It cannot prove or disprove that an account concurrency limit is reached.

## Safe, concrete follow-up

1. For the current fixed runs, preserve their identities and report job-level state. Read W8/W9 evidence only through the already reviewed receipt pipeline, with separate explicit authorization. This diagnosis itself reads no original log or payload.
2. Do not change runner labels, limits, pins, numerical code, or billing to address this snapshot. Provide the full queued job/run identities to an authorized account operator or GitHub support to obtain the missing account-wide scheduler explanation.
3. For future source-only runs, if every commit must be kept, explicitly review GitHub's documented `queue: max` option. Current `cancel-in-progress: false` does not preserve all pending versions. That change prevents replacement, but does not accelerate runner allocation.
4. If independent source-only commits should bypass same-branch serialization instead, a separate reviewed policy change could append `${{ github.sha }}` to the existing warning-source and repair-source group keys, retaining `cancel-in-progress: false`, all matrix limits, and all checks. This increases potential demand, does not affect the already-created fixed runs, and is not proposed for the long native gate without a separate resource decision. No change was applied.

## Visibility limits and preserved failures

Seven GET requests for direct check-suite/check-run, runner, permission, and workflow-nested run-list endpoints were rejected by the connector with INVALID_ARGUMENT / HTTP 400 unsupported-endpoint responses. They are not evidence of GitHub permission denial, billing suspension, or an outage. They are preserved in full, with distinct request records. No alternate privileged route was used. A documented repository Actions-runs collection provided the normal workflow history.

During immutable evidence saving, the inherited freezer reported `create SHA differs undefined` for one already-existing 401-byte rejection document. The complete returned CREATE wrapper was not retained by that inherited helper; this limitation is stated. A single later read-only lookup of the exact expected Git SHA returned all matching bytes. There was no CREATE retry. The original failed state and complete visible error are preserved in storage-history.json.

## Exact evidence and replay

Fifty complete evidence objects comprise eight complete run records, eight complete jobs pages, eight workflow API records, eleven full current/predecessor workflow sources, seven full connector rejection responses, two repository run collections, and six additional complete jobs pages. The 100-run branch page is explicitly only the first page of 658; all numbered histories of the three selected Sub workflows are present. The in-progress collection contains all three listed runs. One 1.37 MB response is stored as two contiguous UTF8 fragments; all other evidence is whole.

Entry: `replayFixedActionsQueueEvidence(packet, readBlobRawString)`. Load replay-input.json, read replay.js in full, and pass a callback that reads the exact complete immutable Git blob string. The entry verifies all source and evidence identities and offsets, reruns the 279 fixed metadata checks, and compares the entire deterministic 80,586-byte result. Fresh replay read 50 unique Git blobs / 2,252,676 bytes. It makes no live Actions requests.

Repository production sources, refs, runs, permissions, and billing were unchanged. Zero original job logs, ZIPs, actual STARTs, native/Torch executions, and Actions mutations.

## Official documentation

- https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
- https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations
- https://docs.github.com/en/actions/reference/limits
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
