# Fixed failed pure join: complete artifact diagnosis

This isolated diagnostic reads the already produced artifact of run 50167447750, replay job 154730500518, at head 452e085f149fb126b97d0bf96ab1c5e4fa8fef1c. That job remains a failure. This source package does not rerun its original source gate, its pure artifact readers, its join body, a compiler, a native process, or Torch.

## Specific observed blocker

The whole original official job log is retained as original-job.log: 69,118 bytes, SHA256 4be190af05217ac0d9d7c72de54f81ddf73edf9e45cf8fd8bf3f74ac359aabbe. It records that replay.py reached the compound assertion at line 866 after the join invocation and after reading corrected-original-join-body-result.json.

The unchanged original code_record helper places co_names, co_varnames, co_freevars and co_cellvars into its result as live Python tuples. JSON writes those four tuples as arrays; decoding produces lists. The wrapper compares the decoded joined source_preflight directly with the live context original_preflight. Their direct dict equality can therefore fail even when every serialized value agrees.

This is a source-level explanation of a real failed assertion. It is not, by itself, a receipt of the original internal result values. This diagnostic authenticates those values before attributing this entire observed compound failure to that representation mismatch.

The complete 65,502-byte failed wrapper is frozen unchanged as original-failed-wrapper.py in this diagnostic namespace, with its original path and immutable revision recorded in the contract. It is only read, parsed and compiled; its original source gate and join are never called. This historical snapshot keeps the diagnostic source pin stable when the production wrapper is repaired later.

## Whole original artifact authentication

The only accepted original artifact is 17181211779, named hia-scoped-complete2487-binary-pure-join-replay-50167447750-1:

- Whole ZIP: 634,225,426 bytes; SHA256 5977bb2416b6591b2eef2be982bceeb2be238f2ea6e5364c438be8ffedc8c385.
- Whole TAR: 4,199,680,000 bytes; SHA256 0744bfdea558a36064cda672ce9066ece87410aaa77468ab7ce4d84a4c0d822d.
- Complete original TAR population: 862 members.

The full 51,045-byte short32 recovery module is pinned unchanged and loaded as the archive reader. Its existing complete_archive function checks all four ZIP members, the entire manifest and checksums, all 21 native receipt fields, all file payloads, modes, headers, links, padding, complete TAR EOF and ZIP CRC. Its historical assertion labels mention other image counts, but its actual predicates use the fixed contract's complete eight-image record; none of its logic is replaced or weakened.

The diagnostic materializes exactly 20 required complete archived members, including all 12 fixed source files. It still reads and verifies all 862 TAR members. The two full original jobs and both full original artifact records are bound alongside the complete original run metadata. All three official populations are read before and after complete archive receipt and must remain identical. The original source job remains successful and the original replay job remains failed.

## Diagnostic comparison

The saved execution, source proof, source preflight and source contract must form a complete identity chain. The original join attempt must retain its exact incomplete flags. All three post-guard success or physical-after files must be absent from the complete original archive.

Eight complete helpers are copied byte for byte from the pinned failed wrapper: need, identity, encoded, parse_json, read_stable, code_record, qualified and whole. The archived join and transport source derivations are independently reconstructed from their full source ledgers, with every forward stage, positional inverse, global inverse and protected complete definition checked. Their bodies are compiled for syntax but never executed.

The diagnostic then evaluates all 11 clauses of the original compound guard. The only representation adjustment is to compare the entire canonical JSON encoding of both complete source_preflight values with the unchanged original encoded helper. No preflight field is omitted, projected, numerically approximated or rewritten. All original schema/status strings, pair and matrix counts, child and recovery counts, both complete HIA source identities, and both exact false execution flags retain their original expectations. The whole original join stdout must equal its original 12-field projection.

A current synthetic control records the entire 19-field CodeType before and after JSON serialization, confirms the tuple/list mismatch, and refuses seven complete-value changes, including list order, bytecode, typed constants, missing fields and integer/boolean substitutions. The saved original preflight is also scanned for actual complete 19-field CodeType records and their four decoded arrays. The original live context object is not available in the archive; its tuple types remain an explicit inference from the unchanged helper, not a claim that the live object was received.

## Complete output and invocation

The isolated workflow has a 30-minute budget and read-only contents/actions permissions. It first pins every complete source and runs a source-only check. It then downloads the fixed original archive once and performs the diagnosis:

    python3.12 -I -S -B tools/scoped_complete2487_binary_pure_failure_v1/diagnose.py --check-only --output "$RUNNER_TEMP/pure-failure/source"
    python3.12 -I -S -B tools/scoped_complete2487_binary_pure_failure_v1/diagnose.py --output "$RUNNER_TEMP/pure-failure/diagnostic"

The complete diagnostic, complete original join result, complete saved preflight, complete original execution, complete stdout/stderr and complete original attempt are exported as seven full zlib streams in 16 KiB base64 chunks. Every stream retains full byte and compressed identities, roundtrip and EOF checks. The unmodified archive reader also exports the complete original native receipt before validating it. A 16 MiB total encoded-report bound prevents an unbounded official log. If exceeded, the diagnostic report is still exported, the command fails explicitly, and all full original files remain in the uploaded artifact for a subsequent complete part receiver. No truncated original stream is presented as complete.

The workflow uploads all diagnostic outputs even after failure, permits one complete upload retry, and verifies the exact finalized artifact identity. Output includes full source snapshots, full original official metadata, the original full manifest/checksums/native receipt, all selected original files, source and physical readback reports, and the complete diagnosis. The large original ZIP is removed only after its complete archive receipt; its fixed source identity remains recorded.

## Qualification boundary

Successful diagnosis would establish the actual saved values and the precise wrapper representation error for this fixed historical run. It would not complete the original wrapper: its later physical, source and CodeType checks were not executed after the failed guard. Current diagnostic physical checks do not replace those missing original checks. This workflow does not modify the original wrapper, its guard, numeric thresholds, workflows or original failure conclusions. Native, runtime, application and full PyTorch qualification remain HOLD.

At source publication, no execution or successful diagnosis of this new workflow is claimed.
