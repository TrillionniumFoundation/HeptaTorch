# Original finite backward inputs on the successor runtime

This is a new native regression over the **unchanged 136 leaf and 148 chain input recipes**. It imports the original independent integer IEEE models and checks all 17 tensor fields. It does not modify the original recipes, expected results, reference archives, qualification scripts, or build bindings.

## Execution evidence at introduction

The native run used the freshly built 2071 executable with SHA-256 3ae131438dd35e6b2bd8d682ec9f604735560368daf945fa39ff79189cd34284. The last report that was directly read contained **267 completed cases out of 284**, with no failure: all 136 leaf cases and the first 131 chain cases. The remaining BFloat16 depth-64 case was still emitting native transport frames.

The execution environment then became unavailable. The already-running process was subsequently polled and returned **exit code 0**. Its stdout and stderr had been redirected to retained local files, so the poll supplied no final counts. The final report could not be reopened after the environment went offline. Therefore the reviewed evidence remains **partial at 267/284**, with a successful process exit recorded separately; a reviewed full284 result is not claimed by this introduction.

The interrupted evidence review concerns this native regression. No local Torch installation was available, and no actual Torch comparison is claimed. A six-case diagnostic execution had previously completed successfully, including both leaf and chain cases and explicit infinity migrations. An independent read-only review confirmed that this runner preserves the frozen finite models, separates nonfinite migrations, and keeps refusal rollback checks.

The intended final report path in that execution environment is /tmp/heptatorch_d911/backward_tests/frozen2071-full/report.json. Raw requests, responses, compressed Owner snapshots, producer copies, and per-case events were retained alongside it. Recover and review the final record, or execute a fresh complete run, before promoting the evidence to a reviewed full284 pass.

## Exact populations and migrations

The original qualification is bound to its original finite-only runtime. The successor accepts nonfinite seeds. This new regression reports three separate populations:

| Original corpus | Original supported finite inputs | Original refusals still required | Explicit nonfinite migrations |
| --- | ---: | ---: | ---: |
| Leaf 220 | 120 | 12 | 4 |
| Chain 221 | 132 | 12 | 4 |

Zero-based migrated indexes are leaf **125, 126, 133, 134** and chain **135, 136, 143, 144**. These are the Half/BFloat16 infinite_seed and nan_seed recipes. Their original expected status remains 7 in the original suite. This new successor regression explicitly expects status 0, checks raw16 first-gradient scatter-copy including signaling NaN payloads, and checks publication and reclamation. Repeated nonfinite arithmetic belongs to typed_backward_ieee_v1.

The output field original_expected_result_changed: false means that the frozen original expectations are not edited. The separate migrated_previous_status and migrated_successor_status fields explicitly record the successor behavior change.

## Run

From the repository root:

~~~bash
python3 -I -S -B tests/typed_backward_original_finite_v1/run.py \
  --binary /absolute/path/to/fresh/heptatorch \
  --output /absolute/path/to/new/regression-record
~~~

The optional --repository identifies another checkout. Diagnostic selection such as --case leaf:0 --case chain:65 always records complete284: false. A successful complete run requires status PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION, complete284: true, and exact population counts 120/12/4 and 132/12/4.

The test does not import Torch. It always records actual_torch_executed: false and frozen_original_qualification_replayed: false. Fresh actual Torch comparison is a separate requirement in the branching and IEEE suites. Passing this regression does not establish the entire PyTorch contract.

## Checks performed

For the 252 original supported inputs, the test uses the original contribution, float32-intermediate rounding, Half/BFloat16 accumulation, gradient layout, and source image functions without modification. All original repeated-backward, clear/rebind, public release, private leaf, and private chain actions are retained. Finite seeds that overflow during accumulation remain in this population. Rank 5 through 64 layouts, offsets, noncontiguous and zero-stride leaf seeds, signed zeros, subnormals, transpose views, and chain depths through 64 are preserved.

Every observation checks all 17 original tensor fields against the frozen model; actual public query/read bytes against the physical Owner; public Storage/Version relationships; the real leaf gradient binding and incarnation; public/private descriptor flags; immediate parent edges; ultimate leaf ViewInfo retains; Storage/Version strong counts; private geometry Holds; and chain metadata. It then checks the exact live census of all eight Owner tables, including the retained descriptor arena pages. Final live tensor, gradient, geometry, and chain metadata populations must be empty. The allocator's declared descriptor pages remain explicitly accounted for.

Every view creation, backward, and clear also runs inside a transaction with a later invalid command. The entire Owner pointer, length, and bytes must return to their prior values. Retained original refusals and malformed controls must leave the whole Owner unchanged and never bind a gradient. Public reads and repeated gradient publication must be read-only.

The 24 retained refusals cover root leaves, aliased seeds, wrong shape, stale saved versions, and family-specific overlap/empty-view or retain-graph/wrong-dtype boundaries. Stale-view public source queries are skipped, as in the original leaf qualification; complete physical images and version state are still checked.

## Dependencies and retained records

The frozen_inputs.json manifest pins byte lengths, SHA-256 values, and Git blob IDs for these eight existing files:

- tests/typed_backward_leaf_v1/cases.py
- tests/typed_backward_leaf_v1/recipes.jsonl
- tests/typed_backward_leaf_v1/model.py
- tests/typed_backward_leaf_v1/support.py
- tests/typed_backward_chain_v1/cases.py
- tests/typed_backward_chain_v1/recipes.jsonl
- tests/typed_backward_chain_v1/model.py
- tests/typed_backward_chain_v1/support.py

The runner reuses transport/session methods and the physical descriptor decoder from tests/typed_backward_branching_v1/run.py, its scenarios.py assertion helper, and the four unchanged dependencies pinned there: wire/protocol.py, wire/owner_client.py, observer.py, and arena.py beneath tests/typed_view_vjp_common_v1/original. Only Python's standard library and the supplied native executable are needed.

Each run retains every native request/response frame, complete compressed Owner observations, per-case calls and 17-field events, and a report with executable identity, input identities, separate population totals, migration statuses, and final reclamation results. The regression, borrowed transport modules, and all eight frozen inputs are copied into the record's producer directory. Source identities are verified before and after execution. The runner fails rather than changing an old expected result or claiming an unavailable Torch comparison.
