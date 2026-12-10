# Consumed incoming ownership at Tanhshrink's second edge

This candidate changes one HIA function in the frozen combined1052 runtime:
`incoming_merge_edge`. The other 1,051 complete bodies, function order,
mathematical kernels, SavedTensor handling, and version-update implementations
remain byte-identical to the parent.

## Observed defect

The unchanged mixed matrix rejects case 8, `chain-tanhshrink-softsign`,
`direct-special17`, after its first backward. The complete native root-gradient
metadata has Version 0; the actual fixed PyTorch reference has Version 2.
All 17 physical gradient values separately pass the frozen numerical comparator.
This numerical observation does not waive the metadata failure.

The additional diagnostic census runs 244 original cases, one independent
native child per case, under the unchanged gate. It finds 22 direct-root version
failures, all with Tanhshrink as the first activation, and 48 second-backward
retained-gradient stride failures. This candidate addresses the consumed
Tanhshrink incoming reference. The separate generic fresh-sum layout defect
still requires its own native correction and qualification.

## Native lifetime correction

`partial_apply_node` computes both edge contributions before `gradient_finish`
merges them. Edge 0 can bind an alias to the parent incoming Storage and Version.
Previously the parent kept its own temporary reference until both merges had
completed. The second merge consequently saw an additional Storage reference
and an additional source incoming holder at descriptor offset 528, preventing
the existing ownership checks from admitting in-place accumulation.

After the second edge's `incoming_describe` succeeds, the new HIA block calls
`incoming_drop_value(parent)`. The existing routine releases that consumed
Storage/Version reference, decrements its source holder count, and clears only
the incoming value descriptor. The cache and precomputed edge workspaces remain
live. A failed release propagates through the existing failure path.

The existing second-edge merge then decides ownership using its original
checks. Its actual numerical writes and original version bump remain intact.
The final `incoming_clear` still performs normal cache cleanup; dropping the
already empty incoming value is idempotent. This patch does not assign a desired
version counter or alter the comparator.

## Exact source identity

| Input or result | SHA-256 |
| --- | --- |
| Frozen parent HIA | 6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf |
| Ownership HIA | 4e90277f79d542603318eaf54e72b8604b60ff724763d9c5388b4d268657ac8b |
| Ownership source contract | 49ecccdf5d32fbc974a5d5a98ca5b4e505e6a567d0297f80de4e3f5a0f6a8c98 |
| Original800 recovered by the complete source chain | aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c |

The source seal completed with exit code 0 and empty stderr. It reconstructs
the complete frozen parent and verifies its complete original800 source ancestry.
The independent two-cold pipeline is a separate running obligation at this
source publication. No numerical qualification is transferred from the parent.

The source controls run all 50 unchanged parent corruptions and their 100
production refusals, followed by six ownership corruptions checked by both
production inverse paths. The two-cold driver is an exact whole-file derivative
of the frozen parent's driver, with only three identity labels changed. Its
derivation record is checked before execution. Source controls and cold builds
must finish successfully before numerical qualification is attempted.

The full 1,092-case mixed suite, original component matrices, inherited runtime
gates, and all physical readers remain required for a final combined candidate.
This source publication does not assert a complete PyTorch rewrite.
