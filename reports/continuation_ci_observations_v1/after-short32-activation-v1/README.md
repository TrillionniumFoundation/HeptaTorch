# Complete CI observations after short32 activation

This receipt preserves five direct GitHub run observations, every returned job and step, two whole completed-job logs and all ten original JSON records. It does not cancel, retry, execute or promote any job.

- Active pure run 50167447750, head 452e085f149fb126b97d0bf96ab1c5e4fa8fef1c: source job 154706337915 completed successfully; actual replay job 154730500518 remained queued. The entire source log is 59,875 bytes. Source success does not qualify the original pure join.
- Log-parts run 50171331999, head cf94607968364e589e99924c9bedcd009e900ecc: preparation job 154719863046 completed successfully; all 36 uniquely indexed part jobs remained queued. The whole 55,792-byte preparation log retains its complete encoded payload-plan row. Its producer announces all 17 original files and the 36,773,862-byte payload. This observer has not decoded that manifest or received those 36 parts.
- Short32 source run 50172778169 and native run 50172778620, head b933045b02e93bc09a26dbc08f3cf6e552777d4a: both remained queued, with jobs 154724929821 and 154724932156.
- F32 source run 50174743511, head eedbdfe4569ec8c51d697c66a4b10ada900ecf23: direct run/jobs APIs confirmed queued job 154731794759. Absence from a commit-run listing is not evidence that this run did not trigger.

The raw artifact API identities are preserved for the successful source and preparation uploads. No ZIP, TAR, member or native image bytes were downloaded by this observation. Runner-reported archival results remain producer claims scoped to their complete original log records.

The receipt verifier rechecks exact run/head/workflow/job identities, whole job pagination, all returned step states, both artifact identities, the entire unfiltered JSONL reconstruction and the explicit source-only boundaries. The complete log strings and raw JSON substrings are retained without parsing and re-encoding their payloads. The observations are snapshots from separate API calls, not an atomic current-state claim.

Reuse the immutable extract-original-json.js and identity-helper.js identified in verifier-inputs.json. Invoke the complete verifier with the raw strings in that input map; its output is observation.json. No production sources, workflows, numerical expectations or refs change in this packet.
