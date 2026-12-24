# SOURCE13 ordinary-integer signal record and focused execution

## Exact failure and minimal correction

The complete original report for run 51614546130 / job 159534859562 remains a failure. It contains twelve PASS controls and one FAIL, ordinal 7 (`wrong-starttime-refuses-signal-before-owned-cleanup`). Its complete traceback reaches `grouped_result -> save` and the existing strict JSON-native readback predicate. The immutable original report is 7339bf24182a972b6695fd1f2fe9375392bf7b8f / 477669 bytes / dcca0b3473ec7e8abef05bceafbb603d55fc528e3691bf582a130eb9fc9b9133. Its original independent root finding is retained by pin in the complete derivation. No original result or timestamp has been rewritten.

The source-level cause is the persisted `signal.SIGSTOP` value. CPython exposes this as a `Signals` integer enumeration. JSON represents its integer value, so a decoded ordinary integer fails the original `exact_value` type-identity check against the enumeration. The same field is present in both the first refusal record and the grouped control result. The original stopped reader already requires `type(original["signal"]) is int` and the exact SIGSTOP value.

The successor changes that one record field to `signal=int(signal.SIGSTOP)`. The actual `guard.signal_exact(..., signal.SIGSTOP)` call, all identity predicates, refusal behavior, process cleanup, and the original `save` and `exact_value` functions remain unchanged. The only other source edit selects an independent namespace. Thirty-five of thirty-six top-level functions are byte-for-byte identical; the one changed function has exactly the field conversion above. The source input has only three complete changes: prefix, the controls program pin, and the stopped-reader module path.

## Runtime package

The corrected SOURCE program and input are at:

- continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source_controls.py
- continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source-input.json

Its CLI remains `python3.12 -I -S -B SOURCE --repository ROOT --input ROOT/INPUT --input-sha256 6796d01733c736eaae2421e05ef21009b70912124307d4dd7ecffc31379d7803 --output FRESH`. The original five program roles, four supervisors/fixture identities, full outer derivation, thirteen names, expected process counts, fourteen actual job fields, and original deadlines are retained. The input still requires the actual job ID `native`. The pure stopped-reader API is unchanged.

The independent focused entry is continuation/outer_process_source_focus_v1/signal-json-v1/invoke_original.py. The new workflow is .github/workflows/hia-outer-process-source-signal-json.yml. It uses the current GitHub SHA, fifteen exact sparse-checkout paths, thirteen runtime files (295349 bytes), and ten complete Python compilations. Before any process control it reads all thirteen files completely, binds the full workflow declaration, and checks its actual job and executing program. After all controls it rereads every input and its physical facts.

The job remains ubuntu-24.04, 25 minutes, with the original 13-minute execution step and 5-minute emission step. The actual SOURCE subprocess still uses the unchanged original outer supervisor with 600 seconds. Its original 600/2040 production API domain, 30-second cleanup bound, original inner supervisor, 5-second timeout controls, and real two-owner cases are unchanged. No timeout has been raised.

## Six explicit persistence-boundary controls

continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/verify_json_boundary.py provides `run_source_boundary(repository, output)` and the pure `read_source_boundary(repository, output)`. Its CLI accepts `--repository` and a fresh external `--output`. It loads the complete original and successor SOURCE programs, reconstructs the entire two-literal derivation, and confirms all thirty-five unchanged functions.

The six controls exercise the original serializer directly: the actual Signals enumeration is rejected in a direct record and a grouped record; an ordinary integer passes both; an unrelated tuple remains rejected; boolean, float, enumeration and ordinary-integer types remain distinct. The two pairs retain identical encoded JSON bytes. Five complete payload files, original expected exceptions, the boundary report, all source identities and physical facts are reread after completion. This helper starts no process and sends no signal. Its synthetic payloads are explicitly marked and do not claim that any of the thirteen process controls ran.

The focused caller runs these six controls before the original thirteen process groups. It freezes and immediately rereads their complete result, invokes the original 600-second SOURCE supervision, requires its complete successful exit/EOF/cleanup receipt, executes the full original stopped reader, and then rereads the boundary evidence and all fixed inputs again. Failure stays failure; stdout, stderr and exit code are preserved.

## Output retention

The original emitter d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433, its two actual SOURCE controls and its single 2 MiB console budget are unchanged. All thirty-nine original roles retain their relative order. Eight additional roles retain the preflight, complete boundary report/readback and five payloads, for exactly forty-seven roles. Existing COMPLETE-or-INDEX allocation is unchanged; there is no truncation and no new priority claim. The always-upload artifact contains the entire scope, including every original process output and every failure file. The three actual context directories are created under this job's fresh scope; they are SOURCE-only directories and are not described as production artifacts.

## Complete reproducible construction review

The core derivation stores both whole endpoints, two ordered literal replacements, every full function-region identity, and all three exact input operations. The caller derivation stores complete old/current endpoints for the focused entry, emitter and workflow: respectively four, three and eleven literal groups. Every forward and inverse transformation reconstructs the complete file bytes.

The hosted replay entry is continuation/outer_process_source_focus_v1/signal-json-v1/review_complete.js; its fixed input is continuation/outer_process_source_focus_v1/signal-json-v1/review-input.json. Call `reviewSource13SignalJSON(input, readWholePin, identity)`. The sealed finding is continuation/outer_process_source_focus_v1/signal-json-v1/complete-hosted-review.json: 207 construction checks, 22 complete inputs, 848515 bytes. It verifies actual original failure retention, entire derivations, all runtime bindings, exact workflow checkout/hash sets, all deadlines, the original guarded signal call, strict stopped-reader type, and complete emission scope.

These are construction checks performed in hosted JavaScript. No CPython, process-control execution, HIA, Torch or new workflow run has been claimed. The new workflow must actually complete all six boundary controls, all thirteen original process controls and both stopped readers before any new SOURCE success is reported. No numerical or production qualification is granted by this package. Original files and workflows are frozen; only the root agent publishes refs and starts the reviewable successor.
