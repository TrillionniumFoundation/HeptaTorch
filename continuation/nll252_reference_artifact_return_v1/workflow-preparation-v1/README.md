# Fixed reference artifact return: UNBOUND workflow candidate

This package prepares a separate consumer workflow. It does not activate a workflow, bind an original artifact, download anything, or execute the consumer.

The original consumer remains `69b0b8aae3e88ef986c0e713399a37a630a326f1` and its original unbound input remains `b0850c5802b5609ab2bd5f3aacd3af556f5f0038`. Their complete source and limits are unchanged. The candidate is stored under continuation; the intended future canonical path is `.github/workflows/hia-nll252-reference-artifact-return.yml`.

## Concrete execution boundary

The future job id is exactly `return-fixed-reference-artifact`. Checkout uses `$GITHUB_WORKSPACE/return-package`; both preflight and consumer run from that directory. The consumer gets the four original CLI options: `--repository`, `--input`, `--input-sha256`, and `--output`. Its output is the fresh sibling `$GITHUB_WORKSPACE/reference-artifact-return-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT`.

Both Python invocations select `python3.12 -I -S -B`. The workflow declares `contents: read` and `actions: read`. Its existing same-repository Actions token, `${{ github.token }}`, is supplied as `ARTIFACT_READ_TOKEN` only to the consumer step. No custom secret or PAT is required. The source preflight does not access that token. Normal checkout remains a GitHub checkout operation; no artifact metadata or body request is made by the preflight.

The current candidate carries the genuine UNBOUND input and an explicit `FINITE_PASS_METADATA = None`. Preflight stops before the consumer step. Output upload is also skipped unless admission succeeded. There is no fabricated run, artifact, digest, RETENTION payload or finite result. No workflow-dispatch inputs permit overriding those bindings.

## Required future binding

Root must obtain the original completed reference run, its unique job and artifact metadata, and the complete original RETENTION stdout payload. The consumer registration must have exactly its seven specified fields. It is not the log-capture registration.

The three `metadata_source_pins` refer to the complete original raw API response bodies for run, jobs and artifact. Saving `JSON.stringify` of a parsed API object does not preserve those bytes and is not acceptable. The job is explicitly projected from the unique object in the original complete jobs body; this does not fabricate a fourth original raw response.

The RETENTION source is the exact timestamp-stripped original printed payload, retaining its bytes and line termination. It is not a new encoding of the decoded object and is not evidence of an observed physical RETENTION file. The unchanged consumer later requires byte equality with the genuine `RETENTION.json` inside the downloaded artifact.

The exact consumer runtime closure has ten distinct sources:

| Role | Authority |
|---|---|
| Consumer | Fixed 69b0 program |
| Bound input | Complete five-field successor of b085 |
| Registration | Bound input registration_source |
| Original run API bytes | Registration metadata_source_pins.run |
| Original jobs API bytes | Registration metadata_source_pins.jobs |
| Original artifact API bytes | Registration metadata_source_pins.artifact |
| Original RETENTION stdout payload | Bound input retention_receipt_source |
| Original reference input | Fixed policy reference_input |
| Original PLAN | Fixed policy plan |
| Complete wheel anchor | Fixed policy wheel_anchor |

Only five sources are currently known in the candidate. Their total is 2,610,978 bytes. This is not represented as an already bound ten-file runtime. The future preflight derives all ten pins from the exact bound input and registration and compares the complete path-and-pin set with its frozen RUNTIME_PINS.

The 2,227,036-byte wheel manifest remains a full file. Future Actions uses `read_bytes()`, checks its stable physical file and all three identities, and never truncates it. This author did not reread the whole wheel manifest in this round: the fixed four-field pin comes from the whole consumer policy and root's prior complete read. The local large-logical-object IO restriction was not bypassed.

## Actual artifact12 admission

The finite prerequisite is the new artifact-storage twelve-method target, run 51898436809 / job 160455982035 / head f7c8336d0e2f4e91d7c3ef919195b091a0e283be. A PASS from the earlier reference12 or Diagnostic15 job cannot substitute for it.

Root must bind the genuine saved complete-result metadata carrier produced by the reviewed a307 reader and ace7 saver. The preflight reads every real UTF8 part and manifest, verifies exact paths, ordinals, offsets and the joined whole identity, then requires:

- The exact fixed finite input and target.
- `PASS_COMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_ONLY` and all seventeen original reader gates.
- Complete successful run and job metadata.
- The exact sixteen-field fixture result, twelve named methods, all original dependency pins, and zero failure/error/skip/xfail/unexpected-success counters.
- No real reference/native execution, no original-entry call, and the production consumer still unbound in those fixtures.
- No native, numerical or formal-acceptance upgrade.

These saved finite metadata parts are a separate workflow-admission input domain, not part of the ten consumer source files. Their physical paths must be explicitly added to the future sparse checkout. The current carrier is null and has no invented identity. No old reader or finite test is replayed.

## Exit, streams and failure preservation

The consumer runs once under `timeout --signal=TERM --kill-after=10s 1200s`. Its own 1200-second Clock remains unchanged. Shell `set -euo pipefail` propagates the consumer or timeout exit. There is no `continue-on-error`, catch-and-success wrapper, pipeline, stdout interception, stderr suppression or packet reserialization.

Original OWNED_LEAF stdout packets and stderr remain visible in the complete merged Actions terminal. The workflow does not invent separate physical stdout/stderr, PID/starttime, EOF or S.execute receipts. The consumer's own files, including CONSOLE.txt when actually written, remain its original outputs.

After successful admission, the upload step runs even when the consumer fails. It uploads the entire existing output directory, including partial files, with hidden files included and no deletion or subset filtering. If the consumer stops before creating the output directory, no artifact body is synthesized; the missing-file warning does not turn the preceding failure into success. If admission fails, consumer and upload are skipped.

The unchanged consumer first constructs its entire packet set and checks the original 2 MiB console gate. An overflow or incomplete return stays a failure; INDEX or descriptor data does not become original body evidence. Uploading partial files does not grant an additional artifact GET or a retry. A later download/readback requires its own fixed, reviewed target and one-call reservation.

## Budgets

The unchanged consumer limits include 1200 seconds of work, 30 seconds per socket bounded by the remaining deadline, 2 MiB of console packets, 2 GiB outer archive, 5 GiB local disk, and all other limits in b085. None is relaxed.

This new consumer job has its own hard 30-minute cap. Step ceilings are checkout 3 minutes, admission 2, consumer 21 and upload 3, totaling 29 minutes before general Actions overhead. The consumer step includes the original 1200-second process plus the external 10-second TERM-to-KILL bound; it does not grant additional consumer work time.

The upload ceiling is new consumer-task preservation overhead. It does not change the original reference job's 45 minutes, original worker's 300 seconds, original retention's 210 seconds or original upload's 60 seconds. Completing a potentially large upload in 3 minutes is unmeasured; a timeout must remain a recorded failure. No RSS, network-throughput or total completion guarantee is claimed.

## Source derivation and review state

The complete finite workflow 84f5 is the source preimage. The seven original complete YAML regions and two subsequent credential corrections produce the new candidate; all nine replacements reverse exactly to that preimage. Root identified the unactivated c7b0 candidate's dependency on an unproven custom secret and missing Actions-read permission. The correction uses the existing Actions token and explicit `actions: read`; `before/root-credential-correction-workflow.yml` retains the entire c7b0 source, and `root-credential-wiring-correction.json` records both full workflow bodies and the complete contract field inverse. The complete original consumer, input, nine concrete interface functions, finite-admission sources, and unchanged reference workflow are included in the derivation. The preimage is also retained at `before/finite-workflow.yml`.

Fixed candidate: 0adeff4f243398f4854a55ae76b18a96b9972e0e / 20110 / 7fa309b8148de7d7544b9c785bf192d09c70feb0e4a0a74cb4dadc887fe462d0.
Binding contract: f5b2ec1b596223e00725ef9815c31e31442d1a20 / 17997 / ef5e4bc8e16530cdaa04f121722bc846bf120cce330c145cac9dca1a6dc3353c.
Complete derivation: 06dcdfebf0d95443deb49eaf5efee19614cbf4d5 / 888918 / 0a7185a8cf0471df8cd0e298c48aa817c7d328217b13f0b9d6f05a421b344c0c.

The author performed only direct source/metadata comparisons. Python compilation, Python execution, fixtures, consumer, original reference worker, log/artifact requests, Actions calls and ref writes are all zero. Independent review and root's final bound-source review remain pending. Formal acceptance remains HOLD0/17.
