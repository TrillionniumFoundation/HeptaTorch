# Build the combined MSE reduction and Adam default-step source

Common3700 composes the MSE reduction-order fix and Adam default-scalar-dtype step state on the same complete common3692 parent. It changes four existing function bodies and adds eight exact donor helpers. The other 3,688 parent functions remain byte-identical.

## Reconstruct from the repository

Use fresh output directories for the existing source dependency chain and this source:

```sh
make -j4 combined-core3700-source
```

The target executes `combined-core3692-source`, then invokes the common3700 v2 composer with both frozen component packages. The output defaults to `build/combined-core3700-source`; change `COMBINED_CORE3700_SOURCE_OUTPUT` for another create-only destination. Existing output trees are never replaced.

When the complete Saved3595 and common3692 aggregates already exist, call the same composer directly to avoid rerunning Make dependencies:

```sh
python3 -I -S -B tools/current_runtime/combined_core3700_v2/source-package/compose.py \
  --parent /absolute/path/to/saved3595/aggregate.hepta \
  --actual-parent /absolute/path/to/common3692/aggregate.hepta \
  --basis-package tools/current_runtime/combined_core3692_v6/native-package \
  --adam-package tools/current_runtime/adam_default_step3695_v1/source-package \
  --mse-package tools/current_runtime/mse_sum_order3697_v1/source \
  --output /absolute/path/to/fresh/common3700
```

The Saved3595 source must be 11,610,531 bytes with SHA256 `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The common3692 source must be 11,877,133 bytes with SHA256 `24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3`. See [the common3692 guide](building-common3692.md) for the parent build and actual MSE192 qualification.

## Composition and original checks

The composer executes the complete Adam3695 producer, including reconstruction of common3692 from all 353 original source files and its complete 691,935-byte proof. It executes the complete MSE3697 producer and original partition gate. Both component aggregates must match their actual complete identities before the join:

| Component | Complete source bytes | SHA256 |
| --- | ---: | --- |
| Adam3695 | 11,881,356 | `7049c2cea429ba39588158e8423b5e8bd133df9a0cec43a87874e6c7bc180fc2` |
| MSE3697 | 11,896,540 | `a213233bbec3aca864469ce882d654ed68585e9c2a813ed22bce8fbd85df861a` |

Removing the MSE change and its five helpers must recover every byte of Adam3695. Removing the Adam changes and three helpers must recover every byte of MSE3697. Removing both must recover common3692. The final source is directly reversed into all seventeen original ancestor sources with the original complete-source inverse reader.

The v2 source requires complete closed source populations and original 0644 modes for the focused producer, 364-file base native package, 12-file Adam component and 25-file MSE component. All original parser, call ABI, DAG, SSA and block-argument checks execute. Six corruption controls exercise missing donor changes, missing helpers, reordered helpers and duplicate definitions. The final capacity planner retains the original 32,768 external-call limit and every original per-unit limit.

Output includes `aggregate.hepta`, `source-admission.json`, the complete component outputs and partition report. The paired compiler/linker build and original numerical matrices have their own execution records.

## Recorded source and cold execution

The v2 source preflight completed under job `1a28c039e03-774e-6dff`. Its [complete outer report](../tools/current_runtime/combined_core3700_v2/evidence/actual-H-preflight-v2/report.json) records 3,700 functions, 32 partition units and 32,355 external calls against the unchanged 32,768 limit. Fourteen complete build-source inverses, seventeen direct ancestor inverses, six source-corruption controls, seven proof-corruption controls and both closed-directory/mode controls passed. The original failed preflight caused by a 0600 component copy remains [separate evidence](../tools/current_runtime/combined_core3700_v2/evidence/actual-H-preflight-mode-fail-v1/); the successor uses a fresh byte-identical 0644 copy.

The paired cold job `1a28c0c6c7c-774e-6ea8` has succeeded with exit code zero and complete durable stdout and stderr. The [original request and launch](../tools/current_runtime/combined_core3700_v2/evidence/H-native-request-v1/) retain the original 1,200-second phase and 3,600-second outer budgets. Its actual source proof must be taken from this cold output, because the complete proof records the actual physical partition paths.

The [37-file MSE192 factory](../tests/mse_common3700_public192_v1/factory-preparation-v1/) passed actual source verification under job `1a28c093fff-774e-6e75`; its [original report and full readback](../tests/mse_common3700_public192_v1/evidence/actual-Mac-factory-source-v1/) preserve all four whole-factory inverses, both complete rank predicates, all original controller/comparer bytes and three actual CLI checks. The native request binds the complete new cold output and rechecks the original 192 cases, 288 backward cycles, 1,680 snapshots and 6,624 frames. The first launch, `1a28c13b5cf-774e-6f2e`, ended at the closed-source preflight because its legacy loader placed execution records in the same directory as the 37 source files. The [complete original error](../tests/mse_common3700_public192_v1/evidence/actual-H-source-layout-fail-v1/) remains recorded. The [v2 loader](../tests/mse_common3700_public192_v1/evidence/H-native-request-v2/) places those unchanged sources in `package/` and records execution outside it. Its seven explicit edits have a complete inverse; the source check, cold checks, numerical inputs and budgets are unchanged. Numerical qualification awaits the successor run and the unchanged strict comparer.

## Qualification scope

The parent common3692 image has an independently completed paired build and original MSE192 comparison. The original same-parent63 comparison retains four forward-loss NaN-word differences that the MSE reduction fix addresses. The Adam extension creates lazy scalar step state using the actual default dtype and preserves the dtype of existing state. Its new matrix covers delayed initialization, default-dtype changes, None/zero gradients, added parameter groups and retained state identity.

The combined source has completed its own paired native build; unchanged strict regressions remain required on that actual image. The complete original35 and fourteen-field lifetime gates retain their original predicates and dependencies. The full rewrite acceptance ledger remains unchanged.

## Completed common3700 observation and active strict checks

The complete 6ea8 paired build reports are archived in `tools/current_runtime/combined_core3700_v2/evidence/actual-H-paired-v1/`: both independent builds have 32 units and 103 identical recorded products, all 66 compiler/linker receipts pass, and the unchanged resource sampler records 167 samples. The root full-report join is in `reports/public_hia_validation_wave_v44/common3700-cold-record-join.json`.

MSE192 native job 6f78 completed with 192 cases, 288 cycles, 1680 snapshots and 6624 public frames on source e9f1ce5f / image 020fe49a. The original full streams and outer reports are under `tests/mse_common3700_public192_v1/evidence/actual-H-native-v2/`. Independent strict comparison remains pending. Pure launch700f remains historically UNKNOWN; its future execution is officially fenced. A separate request preserves the original comparer and2100-second budget while using independent v2 outputs.

The unchanged same-parent63 observer has a new complete common3700 preparation. Its142 original source members and37 factory members are independently hashed and checked against their closed source locks. The original FAIL4 remains retained until a new full native/reference comparison resolves it.

The separate Adam16 default-step matrix exposed72 F32 parameter differences in the original Adam arithmetic path; AdamW observations matched. An isolated HIA scalar-order correction is in progress. This finding does not change the frozen common3700 image or fixed16 reference.

Original35, original14 Owner/lifetime, and full PyTorch acceptance remain open. None of these finite public profiles grants full-framework qualification.
