# Unified publication of one sealed Power stage

This candidate publishes one already returned and immutable stage result from the fixed durable Power reader. It supports the original cases 0–36 and the subsequent noncase phases, including the independent final convergence phase. Author work did not call this publisher, a reader, any old entry, an original evidence getter, Actions, or a ref writer.

## Fixed executable candidate

- Program: `continuation/power_complete_evidence_reader_v1/durable-stages-v1/publication-helper-unified-v1/publish_completed_stage.js`
- Git blob: `67dbc99853ff04c69d626a3cb10970f5d33a8ffe`
- UTF8 bytes: 38668
- SHA256: `591818686144b116d736659a09ff05ac9eb0f51d91ddd4b8e5817c414e16ccc8`
- Complete predecessor/new source bodies and explicit contracts: `complete-source-derivation.json`.
- Direct static source checks: 59; pure synthetic state-transition checks: 38. The latter exercise only the new pure metadata transition and do not represent original Power cases or numerical execution.

## Root caller contract

The source declares `powerPublicationTransition` and `publishCompletedPowerStage`. Root obtains the latter with `Function(sourceRaw + ";return publishCompletedPowerStage;")()`. Root must verify the whole source pin independently before loading it. The asynchronous function was not invoked by author checks.

Arguments are `({sequence, version, expected_execution_workflow, onSeal, extra_payload=[], status_replacements=[], extra_recovery={}}, tools, load, store)`.

Root must explicitly set `Root:PowerFinitePublicationHelper` to this candidate's exact pin. It must supply the exact currently active workflow pin; there is no default to an older workflow. `onSeal` is required and should notify each newly prepared immutable metadata pin immediately. This is separate from the fixed reader's original four-argument interface, which is unchanged.

The helper consumes the existing `R1757:PowerStaged:Receipt:NNN`, `Invocation:NNN`, `Events:NNN`, `Reservation:NNN` stores and `Root:PowerStaged:Progress`. The invocation must be the one closed, persisted single-stage call with exactly one invocation and no prior publication. The complete progress and reservation bodies are whole-read from their actual pins and compared to the stored plain values. The frozen 29-case progress and reservation030 supplied for authoring establish the schema; they are not hardcoded as future runtime state.

## Preservation and state order

The returned receipt remains a complete plain object. It is sealed at `root-receipts/NNN-receipt.json`, then whole-read and compared to the original stored receipt. This is root metadata, without a wrapper or raw original evidence.

The intent, checkpoint and result descriptor are linked by full identities, predecessor, sequence, phase and ordinal. Every actual result part is read by its physical pin, with ordered offsets and its original complete identity. The joined result is checked against the complete logical identity. Its logical hash is never used as a GET locator. Result parts are never reconstructed from parsed values or rewritten; their original UTF8 and signed64 lexical values are retained.

All explicit preparation stores use `PowerStagePublication:NNN`. Root progress, the official next reservation, recovery aliases and the closed invocation's publication field change only after the existing root lease and publication helper return successfully. Each new immutable metadata pin is recorded in the prepared state and sent through `onSeal`. An ambiguous interrupted publication requires root inspection; no automatic retry is implemented.

## Case36 and final are distinct

Case36 increments the successful case count to37, leaves `actual_evidence_complete=false`, and reserves one further invocation. The new reservation explicitly selects only the fixed entry/input/program/reviews, previous checkpoint, sequence and maximum1. It has schema `heptatorch.root.Power-fixed-entry-stage-reservation.v2` and selector `FIXED_ENTRY_INPUT_PREVIOUS_CHECKPOINT`; it contains no guessed phase or ordinal.

Root's postcase invoker uses the reservation's fixed entry and previous checkpoint. The reader decides owner-audit batches, owners, transport, functional, external, remaining-member batches, api and final in its original order. Noncase stages do not increase the case count. The publisher never calls that reader itself.

Only a final receipt with `COMPLETE_ORIGINAL_EVIDENCE_CONVERGED`, its complete final result and entire preceding checkpoint chain permits `actual_evidence_complete=true`. Final has `next_reservation=null` and creates no new reservation. Native numerical, full PyTorch, CPU installation and SOURCE-transfer qualifications remain false or pending.

## Bounds and scope

The existing stage's 400000-byte physical part and checkpoint limits, 16MiB derived-result limit, 8MiB checkpoint-chain/progress metadata boundary and all original evidence/resource limits remain distinct. Publisher reads are bounded derived metadata, not original Owner/native/reference bodies. The root metadata IO may cache metadata; this candidate does not claim that publisher heap use is zero or measured.

No real publication, receipt parser, original artifact, log, original experiment, native execution or full SOURCE gate was exercised by this package. Root must independently review this candidate before its first actual use.
