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

## Qualification scope

The parent common3692 image has an independently completed paired build and original MSE192 comparison. The original same-parent63 comparison retains four forward-loss NaN-word differences that the MSE reduction fix addresses. The Adam extension creates lazy scalar step state using the actual default dtype and preserves the dtype of existing state. Its new matrix covers delayed initialization, default-dtype changes, None/zero gradients, added parameter groups and retained state identity.

The combined source requires its own native build and unchanged strict regressions. The complete original35 and fourteen-field lifetime gates retain their original predicates and dependencies. The full rewrite acceptance ledger remains unchanged.
