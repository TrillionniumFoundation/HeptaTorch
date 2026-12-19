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

The source preflight `1a28c039e03-774e-6dff` completed with 3,700 functions, 32 partition units and 32,355 external calls against the unchanged 32,768 limit. Fourteen build-source inverses, seventeen direct ancestor inverses, six source controls, seven proof controls and both closed-directory/mode controls passed.

Cold job `1a28c0c6c7c-774e-6ea8` completed two independent builds with 103 byte-identical products each, all 66 compiler/linker receipts, four successful phases and 167 resource samples. The [complete 28 original records](../tools/current_runtime/combined_core3700_v2/evidence/complete-actual-H-cold-v1/) include the 1,229,792-byte composition proof and 343,647-byte physical source admission. The [root review](../reports/public_hia_validation_wave_v45/complete-cold-root-review.json) joins the complete receipts, streams and inventories. Original phase and outer budgets remain 1,200 and 3,600 seconds.

The complete source is 11,900,763 bytes, SHA256 `e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03`. The image is 13,471,744 bytes, SHA256 `020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6`.

## Completed finite MSE regressions

Both profiles below execute and compare that exact common3700 image against their unchanged fixed references.

| Original profile | Cases / cycles | Snapshots / public fields | Frames | Exact F32 words | Differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public192 MSE | 192 / 288 | 1,680 / 20,160 | 6,624 | 6,146 / 6,146 | 0 |
| Same-parent63 MSE | 63 / 126 | 756 / 9,072 | 2,646 | 3,668 / 3,668 | 0 |

Public192 native job `1a28c17f7fd-774e-6f78` and strict job `1a28c417845-774e-7161` completed with exit zero. The [complete native archive](../tests/mse_common3700_public192_v1/evidence/complete-native-v2/) preserves all 1,504 original files and 10,627,231 bytes. The [full strict report and source inverses](../tests/mse_common3700_public192_v1/evidence/actual-pure-v3/) retain the original numerical policy with zero tolerated words. The read-only archive verifier checks all members and every complete request/response frame.

Same-parent native job `1a28c29214d-774e-7044` and strict job `1a28c2b9a35-774e-706d` also completed with exit zero. The [complete original63 package](../tests/mse_same_parent_common3700_v1/evidence/complete-public-primary-v1/) contains 560 original files plus its manifest, complete native/strict/fixed-reference reports and both actual jobs' full streams. Independent checks compare every snapshot, shared input handle, held-gradient identity and gradient version 1/2. The old common3692 FAIL4 remains recorded; this common3700 run resolves all four NaN-word differences.

The [first loader's closed-source failure](../tests/mse_common3700_public192_v1/evidence/actual-H-source-layout-fail-v1/) is retained. Its corrected loader preserves all 37 source files and writes execution records outside that directory. Pure jobs `700f` and `7097`, and the original same-parent native job `702c`, retain historical UNKNOWN outcomes and official future-launch fences. Successful successors use independent output roots.

## Adam parameter-order correction

The separate Adam3695 public16 image exposed 72 exact F32 parameter differences: four ordinary-Adam and 68 AMSGrad-Adam differences. All eight AdamW cases matched. The [original failure](../tests/adam_default_step3695_public16_v1/evidence/actual-strict-fail-v1/) and [complete fixed reference and historical custody](../tests/adam_default_step3695_public16_v1/evidence/actual-reference-complete-v2/) are preserved.

The [focused HIA correction](../tools/current_runtime/adam_addcdiv_order3700_v1/) changes only `owned_adam_element` and `owned_amsgrad_element4`. It scales the uncorrected first moment using the fixed upstream Adam `addcdiv_` scalar order. Five reversible instruction edits per function preserve the moment, denominator and existing `powuf` implementation. Root checks reproduced both complete inverses, four corruption controls and all 480 saved-reference-state parameter tails exactly.

This correction requires an independently built immutable successor and the original full16 native/strict regression. The 480-state diagnostic is not native execution. Nonexact bias-correction domains and complete hyperparameter semantics remain open; existing numerical qualification is not transferred to a different image.

## Remaining acceptance gates

Original35 and original14 Owner/lifetime retain all original predicates, fields and same-image requirements. ND192's existing native observations require the original strict comparison with a fully admitted current reference environment. The complete PyTorch declaration, derivative and subsystem acceptance ledger remains HOLD. These finite MSE regressions close their recorded numerical blockers without replacing full-framework requirements.
