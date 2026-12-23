# Independent SOURCE review: logical/tracked report JSON boundary

## Decision

The repair preserves the original strict file/JSON custody and the full logical/tracked SOURCE checks. No blocking source defect was found in this independent review. This review requires a new actual CPython result before the repaired SOURCE gate can pass.

The independent subject is READY `2b49b912322f1e02808b8c593db9336951852733`, published at `3223a65c25a477a7e7369b398bdb614fba6d974b`.

## What was verified

- Whole-read all eight candidate payloads, all three route predecessors, the original logical metadata producer, inherited predicate producer, logical fixture and current complete package verifier.
- Replayed 15 exact literals across source, post-stop emitter and workflow, in both directions, against complete immutable bodies.
- Compared all twelve complete custody regions with the original code and declared region bodies/identities.
- Checked all 25 original top-level regions: 22 are byte-identical. Three report-related regions change; two explicit report-boundary functions are added.
- Verified the complete final encode/bound/write/whole-byte/physical-readback block remains unchanged.
- Reconciled 679 inputs with 270 Python files. Original rows674 and675 update the SOURCE and post-stop wrapper; one derivation file is appended. The original601 prefix and all other676 old rows retain their position and identity.
- Independently parsed the complete681 push and sparse path lists, checked their exact union with all679 inputs plus fixture and workflow, and joined every path to its exact regular-file blob at the published commit.

## Failure and repair semantics

The original nested metadata producer explicitly returns tuple-valued shape and strides. JSON represents those values as arrays, which decode into lists. The original writer requires `decode(saved) == value`, so the original tuple-containing action details fail its value readback.

The repair copies action details into an explicit JSON domain. It preserves JSON-compatible values and structure, converts exact builtin tuples to arrays, records each conversion path and length, and leaves producer objects unchanged. Unsupported types, non-string keys, nonfinite floats and cycles are refused.

The seven candidate controls compile and execute the actual original metadata AST, require the original strict writer to reject four tuple fields, and then use the same writer to validate the explicit normalized copy and the actual recorder result. This is a source inspection of the required controls; the peer did not execute CPython.

## Retained gates and evidence

The322 method controls,18 composition controls, all375 predecessor and277 current tracked controls, portable/plan/selector controls, full package import checks, full fixed-input retention and two original emitter controls remain required. The final validation additionally rereads the complete small seven-control report and compares its physical receipt and rows.

The new report role is first in the selection list. All eight original roles retain their order. The original2 MiB console limit, complete-or-INDEX behavior,600-second SOURCE deadline and30-second forced cleanup remain unchanged.

The complete main and tracked reports still require same-job physical/value reread. Native constructor/admission remain HELD. Runtime, qualifier, HIA, numerical cases and the original seven-family F64 composition are unchanged.

## Scope

All actual verification performed by this peer was hosted JavaScript byte/identity, derivation, roster and Git-tree work. The peer did not run CPython, HIA, native code or Torch; read new CI logs/artifacts; access upstream sources; change refs; or start jobs. The original actual122 failure remains a failure.
