# Cumulative HIA backward-error gradient semantics

The complete public entry passes all **39 supervised phases** on one freshly compiled native image. The frozen sixteen error scenarios improve from **0/16 on V24 and V25v1 to 16/16 on V25r2**, including all 32 observed error events, sixteen lifetime checks and sixteen saved-wire replays. All preceding F64, complex, seed and historical populations retain their original checks.

```sh
make native-error-grad-v2-reproduce
python3 build/rankn-error-grad-r41-v2/python.py build/rankn-error-grad-r41-v2/example.py
```

Use Python 3.12 and an absent output directory. [Public entry instructions](PUBLIC_ENTRY.md), [qualification](QUALIFICATION.json) and the [complete execution report](evidence/complete-entry.json) record the exact command, source chain and product identities.

## Behavior implemented

Backward through self-multiplication can update a retained output gradient before reporting a saved-version or freed-graph error. The previous runtime rolled back those updates with the error. V25r2 captures the retained gradient, completes its cleanup, preserves the original error category, and commits that specific state transition through the existing owner transaction. A private marker is accepted only with the validated original single backward request, matching complete response, zero response payload and genuine status 5 or 6. The public response retains its ordinary error representation.

The same source increment admits no-grad fill through the fully validated high-rank tracked-view path and permits `grad = None` for a validated self-multiplication output. Both reuse the existing storage/version writer and gradient unbind/collection logic.

Five existing HIA functions change and one helper is added. The remaining 3,959 complete V24 function bodies, every owner placement, module dependency edge and all original compiler/linker limits remain unchanged. The image contains 3,965 functions, 183,495 instructions and 32,087 external calls, leaving 681 under the original limit. [Whole-function patch](PATCH.json) and [source inverse](evidence/source46-roundtrip.json) retain exact before/after bytes.

## Independent observations and complete reproduction

The new reference executes actual Torch 2.15.0+cpu at git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The sixteen cases combine rank 5 and rank 64, leaf and transposed-view inputs, cold/warm saved-version errors, freed graphs, and resetting a retained gradient to None. Each observes two failed backward attempts.

Comparisons cover complete retained-gradient logical F64 bytes and metadata, object/storage replacement relationships, leaf-gradient error-time stability, held old gradients, and unchanged forward/seed snapshots within each backend. The [frozen scope](../rankn_error_grad_r41_v1/SCOPE.json) distinguishes those checks from recorded exception text, absolute object/storage identifiers, initial leaf write counts and cross-engine forward layout. Forward layout is the next independent compatibility increment.

The full entry restores source and native tools, verifies seven complete 46-file source inverses, performs all 42 compilations and one link afresh, and executes these unchanged populations:

| Population | Result |
| --- | --- |
| Original F64 tracked views / multiview | 32 / 8 passed |
| Independent F64 / reductions / self-multiplication | 16 / 6 / 16 passed |
| Complex construction, alias and fill | 184 passed |
| Tracked leaf / tracked view / computed seeds | 6 / 6 / 6 passed |
| Leaf self-multiplication / high-axis seeds | 16 / 14 passed |
| Backward-error gradients | 16 cases, 32 error events passed |
| Historical numerical / protocol | 2,130 / 14 passed |
| Paired-client example / launcher controls | Passed / 6 passed |

The historical six-case seed-domain observer still records four passes and two preserved refusal-expectation failures. Separate actual-Torch positive references validate those two newly admitted geometries. Its original expected outcomes remain unchanged.

Independent postchecks rehash all 3,613 accepted inputs with their nine identity fields, all 43 cold-process streams and 194,354 historical raw frames. The exact image SHA256 is `5d75eeff6dd88fabc25b2bf68b72024a59e852f9c170494721a95122543f2592`.

## Evidence and integration

The independent seven-group F64/leaf and historical2130/protocol14 runs include their complete [F64 raw archive](evidence/independent-f64-leaf-raw.tar.gz) and [historical raw archive](evidence/independent-legacy-raw.tar.gz), with 1,637 and 13,048 members verified after local transfer.

The complete original Torch, V24 baseline, failed V25v1 and passing V25r2 error observations are included in the [original-error16 archive](../../../artifacts/current_runtime/rankn_error_grad_r41_v2/original-error16-raw/). The 289-member [fresh-entry summary archive](evidence/complete-entry-small-products.tar.gz) includes every outer phase record, execution stream and selected full reports. Fresh-entry per-case raw directories remain complete on the execution host and are separate from that summary archive.

CI includes all 614 recorded repository inputs through 45 sparse patterns. The [input closure](evidence/ci-input-closure.json) verifies exact new input bytes and the unchanged published predecessor closure. Hosted CI results are tracked independently from the completed local native qualification.

Default runtime promotion and the seventeen whole-project acceptance gates remain open. The next integration work evaluates the original 35-group/16,365-case suite and public F64 1,124-case/1,175-session gate against the cumulative runtime, together with the independent forward-layout correction.
