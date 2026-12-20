# GitHub Actions queue diagnosis

This package preserves complete official metadata and exact workflow sources. It changes no workflow, run, job, branch, or ref. It reads no job log and downloads no artifact.

## Findings

- dptr run 50565526262 / job 156025504997 is officially completed/success. The complete artifact identity is preserved in handoff-dptr.json. Full report reception is a separate task; this metadata does not qualify the payload.
- fixed1071 run 50555634386 continued to report queued while deliver (4), job 155998393560, first ran and then completed successfully. Its complete run, jobs, and artifact lists are preserved at both observed stages. W4 ran from 2026-12-20T03:25:28Z through 03:25:47Z. No W4 log was read in this diagnosis.
- Generator64 job 156039285540 and Tensor receiver job 156042288008 remained queued, with runner_id 0, empty runner_name and zero steps at the final targeted read. Their exact workflow sources have one ubuntu-24.04 job and no needs, concurrency group, matrix or environment gate. Their queued started_at fields equal creation time; these values are not treated as evidence that execution began.
- The first complete queued listing contains 15 runs and 58 job rows: 45 queued, 2 in_progress, 11 completed. At that same collection stage the run-level in_progress listing returned zero. These independently fetched responses are not an atomic census.
- Four newer main-branch runs are pending without instantiated jobs and share the exact concurrency group of an older unfinished run: Native HIA, Current HIA Runtime, CPU RNG, and finite rank-N. The source serialization constraint is established; a separate server-side queue reason is not exposed.
- fixed1071 deliver has needs: prepare, whose job already succeeded, and max-parallel: 2. Current Runtime transport has max-parallel: 4 and an already completed build dependency. These are local matrix caps and do not establish a repository or organization-wide runner limit.
- Four queued original35 source runs use identical complete workflow bytes and the same checker/contract pins, with no concurrency coalescing. Complete candidate input equality has not been established, so this package does not designate any run as safely disposable.
- The pending endpoint returned a reported total of 73 but four actual rows; a later page-two request reported total four and no rows. Both complete responses are kept. No claim of 73 observed pending runs is made.

## Supported next actions

Consume the already completed dptr and W4 evidence instead of re-running their producers. Use job-level status to follow the remaining matrix work. An authorized repository/organization operator can inspect Settings → Actions → Runners → GitHub-hosted runners, including Active jobs and All jobs usage. That is the documented place to inspect actual hosted-runner usage and limits. Neither the present metadata nor the connector errors establish billing, account quota, or an outage.

The check-run and repository/organization runner-inventory URLs were rejected by the connector URL allowlist with INVALID_ARGUMENT. Their complete original tool responses and request URLs are preserved. This is not a GitHub account-permission response. No alternate endpoint was used to bypass that restriction.

Any future original35 de-duplication needs a complete input comparison and an explicit decision about preserving the earlier evidence. This package cancels nothing and changes no runner label or concurrency rule.

## Reproduction

Load identity.js, loader.js and ready.json. Call replayActionsQueueDiagnosis(ready, readBlobRawString, U), where readBlobRawString returns the complete immutable UTF-8 text for the supplied Git blob SHA. The loader hashes every full original, preserves input order, executes the finite source/metadata analysis, and compares the complete 226,301-byte result. The fresh replay read 44 unique blobs / 2,505,741 bytes and passed all 479 checks.

The diagnostic reader's first attempt compared its publication destination path with the workflow's original repository path. That source-only reader failure, complete before/after inputs and exact reverse edits are retained. The corrected reader uses an explicit original_repository_path. No official original or workflow production byte changed.

## Primary documentation

- https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
- https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations
- https://docs.github.com/en/actions/how-tos/manage-runners/github-hosted-runners/view-current-jobs
