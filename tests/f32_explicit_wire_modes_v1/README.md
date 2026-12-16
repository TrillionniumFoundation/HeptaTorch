# Complete 720-case F32 explicit wire modes

This package runs the complete original 720-case F32 lifetime population through the distinct opcode 60012 backward entry of the exact 2454-function runtime. Each invocation selects one of the four mode pairs 00, 01, 10, 11 through two required CLI flags. It requires a fresh actual Torch reference with those flags and the complete original physical replay.

These files implement a qualification route. Their publication does not assert a native or Torch execution result. Public qualification remains HOLD. The original failed 2440/720 run remains failed. The separate default-01 legacy 57/217/221 route retains its own scope.

## Exact source and cold pair

The admission requires the complete output of tools/current_runtime/f32_factory_mode_transport_v1/compose.py:

| Source | Bytes | SHA256 |
| --- | ---: | --- |
|Original 2440|7567571|c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e|
|Explicit-argument 2452 parent|7653654|8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd|
|Explicit-wire 2454|7659142|34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314|

The profile is f32-factory-mode-transport2454-v1 and the partition prefix is hiaf32factorymodetransport.

admission.py reexecutes the full constructor, both full parent inverses, complete partitioning into 44 units, the original source and stack predicates, all 88 objects, both complete native images, all 90 compiler/linker process receipts and every retained input snapshot. It binds the original compose/partition/cold-a/cold-b argv and 600/600/7200/7200 deadlines. A compile/link PASS supplies no numerical PASS.

The selected binary must be application/cold-a/heptatorch and its report application/candidate.json. Original canonical source and toolchain paths remain part of the receipts. A future combined runtime requires a separately reviewed successor admission; this package does not silently admit a different source.

## Actual wire contract

Each backward request is eight little-endian uint64 words, 64 bytes:

| Word | Field | Actual value |
| --- | --- | --- |
|0|opcode|60012|
|1|version|1|
|2|action|1|
|3|public_handle|Actual result Tensor handle|
|4|optional_seed_handle|Actual seed Tensor handle; every fixed case has a seed|
|5|retain_graph|Original literal 0 or 1|
|6|deterministic_algorithms|Selected literal 0 or 1|
|7|fill_uninitialized_memory|Selected literal 0 or 1|

The selected flags are per-call values. No Owner mode field is introduced. The source proof retains the original Owner layout, entry/frame transaction machinery, post-command synchronization and original 221 handlers.

Every successful backward response retains actual opcode 60012. The complete raw responses are never relabelled 57, 217 or 221.

## Unchanged lifetime and physical predicates

Only the 23 case batches use the new subclasses of lifecycle.Runner and lifecycle.Replay. They convert valid backward commands before calling the unchanged original call implementation. All existing ordered-response, transaction-status, complete rollback Owner/pointer, physical frame, EOF and lossless Owner-store checks remain active.

The whole lifecycle.execute body runs unchanged. It retains graph construction, exact numerical and Version comparisons, six commits, eighteen phases, private graph ownership, original getters, clear, views, explicit acquisitions, releases and complete reclamation.

The accepted original recipe forms are:

| Recipe entry | Complete form |
| --- | --- |
|57|57,target,seed,keep|
|217|217,2,1,target,seed,keep,0,0|
|221|221,2,1,target,seed,keep,0,0|

Conversion covers all six committed backward calls and all three backward requests at the start of the original late rollback frame. The remaining clear/get/view/acquire/late-refusal commands stay unchanged. The frame retains expected status 7 and exports no partial responses.

The 24th controls session uses lifecycle.Runner or lifecycle.Replay directly. Every original invalid legacy control reaches its original entry point, including malformed retain values and reserved words.

## Complete case records and honest coverage

Each cases.jsonl row retains:

- complete_original_lifecycle_result: the entire unchanged execute return value, with every original field;
- complete_wire_backward_receipts: all nine translated requests, their recipe forms, actual words, frame numbers, labels, flags, complete packet identities and successful response opcode;
- explicit factory_mode and actual_backward_interface=60012-v1-action1;
- actual_legacy_backward_forms_qualified=false and raw_response_opcode_relabelled=false.

The original entry_order, backward[].entry and rollback_entries inside the retained original result describe the recipe schedule. They do not claim actual execution through those legacy backward entries in this route.

Reports retain the original census as recipe_coverage and bind actual_wire_coverage separately. The saved-gradient control flips the same one byte under complete_original_lifecycle_result.backward[0].gradients.root.logical_hex. Its complete copy, inventory, unchanged raw transport/Owner and intended full-comparison rejection predicates remain intact.

## CLI and evidence layout

All host commands use unoptimized CPython 3.12 with -I -S -B. The private actual Torch process keeps its original -I -B invocation.

| Program | Required arguments |
| --- | --- |
|native.py|--runtime, --build-report, --reference, --output and both mode flags|
|replay.py|The native arguments plus --native|
|negative.py|The replay arguments; a fresh reference is mandatory|
|launch.py|--runtime, --build-report, --reference, --output and both mode flags|
|qualify.py|--application, --evidence, --output and both mode flags|

The two required mode flags are --deterministic-algorithms and --fill-uninitialized-memory, each accepting only 0 or 1. The reference mode fixes warn_only=false. Neither native execution nor pure replay infers the selected mode from an existing report.

The physical fresh reference implementation remains in tests/f32_explicit_factory_modes_v1. Its cases.py, reference.py, reference_rows.py, reference-edits.json, collect.py and reference_custody.py stay pinned and unchanged. Invoke collect.py and reference_custody.py with the same two flags. The final reader checks the actual physical reference.py argv and the complete original private interpreter, wheel, lock, installed-member, process and stream custody.

For each selected mode, retain these paths relative to its evidence directory:

| Path | Meaning |
| --- | --- |
|lifecycle-reference/observed|Fresh complete 720-case rows and reference report|
|lifecycle-reference/report.json|Full supervised collector report|
|lifecycle-reference/readback.json|Complete fresh-reference reader provenance|
|lifecycle-reference-custody.json|Full private environment and reference custody|
|lifecycle-qualification|launch.py output: native, replay, gradient-control and processes|

The original private-environment and dependency before/after reports required by reference_custody.py remain mandatory. The directory passed to qualify.py --output receives report.json.

launch.py supervises native, replay and gradient-control with the unchanged 10800/10800/2400 deadlines and forwards both flags to every child. The private saved-gradient reader keeps its original 1800-second deadline.

## Full denominators

| Population | Each selected mode | Four independently completed modes |
| --- | ---: | ---: |
|Actual reference graphs|720|2880|
|Actual reference backwards|4320|17280|
|Actual native graphs|720|2880|
|Actual 60012 commits and successful 60012 responses|4320|17280|
|Backward requests in late rollback frames|2160|8640|
|All actual 60012 backward requests|6480|25920|
|Complete lifetime phases|12960|51840|
|Native application sessions|24|96|
|Original full rollback frames|5800|23200|
|Private-leaf backward commits|1440|5760|
|Private-intermediate backward commits|720|2880|

Application sessions exclude compile/link processes. Every mode requires its own complete fresh reference, native evidence, physical replay, negative control and final report. A PASS for one mode does not establish another mode.

The final schema is heptatorch.f32-explicit-wire-modes.complete-qualification720.v1. Success is PASS_COMPLETE_EXPLICIT_WIRE_MODE720_NUMERICAL_AND_PHYSICAL_LIFECYCLES, scoped to complete_original720_one_explicit_factory_mode_on_exact2454_image. The result retains public_qualification=HOLD, original_failed2440_run_reclassified=false, other_mode_pairs_qualified=false and actual_legacy_backward_forms_qualified=false.

## Source proof and review boundary

qualification-edits.json records all 111 literal edits across the six complete default parent files: admission.py, native.py, replay.py, negative.py, launch.py and qualify.py. It retains exact source identities, multiplicities and complete forward, positional inverse and global inverse journals. The receiving admission independently replays all three directions and checks stable complete physical reads.

adapter.py is separately authored. Its complete identity is pinned in admission.py and the ledger. The new native/replay methods and adapter functions participate in the original complete nineteen-field recursive CodeType comparison.

The complete default source derivations and original frozen lifecycle inverses remain part of the proof. The entire complete_inventory and workspace_phase_census functions are unchanged. The whole cold_binding function and old numerical/physical producer-reader bodies are preserved.

Source review comprises complete reads, byte/hash checks and JavaScript inverse replay. It claims no Python import, native application or Torch execution. Actual full runs must establish numerical qualification.
