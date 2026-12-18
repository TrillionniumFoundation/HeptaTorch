# Shared overlapping leaf with two retained clone branches

## Current status

This directory prepares a separate 252-case fixed-PyTorch reference population. The complete original168 producer is preserved as `basis/dual168.py`; ten explicit whole-source edits reproduce the new producer and invert to every original byte.

The functions V8 checker actually completed the whole forward/inverse transformation, exact lexical comparison of all 15 original non-main function bodies, all 252 integer geometries and five rejecting geometry controls. Its complete report and full population are included.

**No Python AST checker, Torch reference, HIA, native executable, or new remote job has run for this population.** `check-source.py` is prepared for a later source-only Python run. Both request files are plans with `launched: false`. No existing 168, 408 or 876 result is reused as a result for these cases.

## Fixed population

The population is 7 leaves x all 6 unordered pairs of the 4 original views x 2 dtypes x the 3 original patterns = **252 cases and 756 backward calls**. Leaf offset remains 1. Every physical leaf capacity remains `extent + 4`; no padding was added to make a view fit.

| Leaf | Shape | Strides | Physical extent | Capacity in words |
| --- | --- | --- | ---: | ---: |
| pair_collision | (2,2) | (1,1) | 3 | 7 |
| row_broadcast | (2,3) | (0,1) | 3 | 7 |
| holey_four_way_collision | (4,4) | (2,2) | 13 | 17 |
| rank6_binomial_counts | (2,2,2,2,2,2) | (1,1,1,1,1,1) | 7 | 11 |
| rank6_collision_vector_tail_holes | (2,2,2,2,2,2) | (1,1,2,4,8,32) | 49 | 53 |
| rank6_all_zero | (2,2,2,2,2,2) | (0,0,0,0,0,0) | 1 | 5 |
| rank6_visible_vector_boundary | (2,2,2,2,2,2) | (1,1,2,4,8,16) | 33 | 37 |

| View family | Shape | Strides | Absolute offset |
| --- | --- | --- | ---: |
| wide_overlap_zero_origin | (2,extent+1,1) | (1,1,1) | 0 |
| wide_overlap_leaf_origin | (2,extent+1,1) | (1,1,1) | 1 |
| step2_overlap_zero_origin | (2,2,1) | (2,2,1) | 0 |
| tail_overlap | (2,2,1) | (1,1,1) | extent |

All leaves and both selected views in every case are genuinely overlapping, and every absolute view address fits the original capacity. The largest view has 100 logical elements. The full population file includes every leaf address, every view address, every physical seed address and each three-step state plan.

The original all-zero leaf has extent 1. For that leaf, `wide_overlap_leaf_origin` and `tail_overlap` have identical metadata. All six resulting dtype/pattern cases are retained. The producer constructs and checks two distinct view Tensor objects, records their complete Tensor and StorageImpl relations, and does not describe their metadata as different.

## Observed graph and state transitions

Each case uses one shared leaf and two distinct views. Each view feeds two `clone(preserve_format)` operations, and all four clones retain their gradients. The clone output strides are observed; a full address enumeration verifies dense, injective storage and exact logical/physical data without assuming canonical clone strides.

The five gradient targets, in order, are the leaf, branch0 clone0, branch0 clone1, branch1 clone0 and branch1 clone1. Only the selected branch's last clone receives each backward call.

| Step | Branch | Seed rotation | Gradient presence after backward | Clear afterward |
| ---: | ---: | ---: | --- | --- |
| 0 | 0 | 0 | present, present, present, None, None | no |
| 1 | 1 | 5 | present, present, present, present, present | all five targets |
| 2 | 0 | 11 | present, present, present, None, None | no |

Every step records all five nullable gradient observations. An unselected branch must retain None or the exact prior Tensor, geometry, physical words and Version. Clearing all five targets must leave the held gradient payloads and Versions unchanged.

The producer holds every gradient that actually exists at each step: 3 + 5 + 3 = 11 observations per case. Repeated holdings of the unchanged branch0 gradients after step1 are intentionally retained. It records step/target labels, all held values, Tensor identity matrices, the original data-pointer matrix, and the StorageImpl `_cdata` matrix after every step and at the end.

Read-only hooks on the leaf and all four clones return None. The expected hook counts are (3,2,2,1,1), with exactly the leaf and selected branch receiving a new hook at each step. Hooks retain observed plain data, not the incoming Tensor. All original input leaf/view/clone/seed words, physical padding, geometry, StorageImpl relations and Versions are checked unchanged.

The 252-case plan therefore contains 3,780 nullable target observations, 2,268 hook calls and 2,772 held observations. These are planned observation counts, not completed numeric results.

## Fixed runtime and bounded resources

The original whole-wheel and seven actual loaded-core checks remain byte-for-byte in the producer. The wheel is the same 209,530,490-byte torch 2.15.0+cpu cp312 wheel, SHA256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`, with PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.

The reference launch plan keeps the original fixed Python executable (8,020,928 bytes, SHA256 `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f`), `-I -B`, AVX2, one thread, one CPU, 2 GiB memory, nice 10 and 600 seconds. It requires fresh before/after verification of that executable. The saved earlier Python H observation is provenance only. This is neither a fresh-installation claim nor a complete 17,467-file environment qualification.

The source-only Python plan keeps `-I -S -B`, one CPU, 512 MiB, nice 10, 120 seconds and the original 20 GiB free-space floor. It parses the actual Python AST, checks full source forward/inverse transformations, executes only the two pure population functions, and compares all 252 rows with the independently prepared V8 population. It does not import Torch.

## Files and reproducibility

- `producer.py`: the final ordinary PyTorch producer, 22,830 bytes, SHA256 `b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1`.
- `basis/dual168.py`: the complete fixed 15,806-byte original producer, SHA256 `76ce083c0e505dca0ac686d4b3f091d6641da63ef832926e3e36a0e07bde697d`.
- `source-edits.json`: all ten old/new fragments and exact forward byte positions; reverse them in reverse order to recover the entire basis.
- `complete-population.json`: all 252 complete integer cases and three-step plans.
- `check-source.py`: prepared Python AST/inverse/population checker; it has not run.
- `plans/source-check-request.json` and `plans/reference-request.json`: unlaunched, stable-identity requests and preconditions.
- `reports/typed_overlap_branch252_reference_v1/source-only-v1/geometry-check.js`: the actually executed pure V8 checker.
- The corresponding `geometry-report.json`, `execution-scope.json` and `source-manifest.json` distinguish executed source checks from pending Python and numeric work.

The V8 check can be reproduced by loading the complete pinned `basis/binary-helpers.js`, obtaining `binaryHelpers()`, then loading `geometry-check.js` and calling `checkBranch252(basisText, producerText, JSON.parse(editsText), helpers)`. The helper source is preserved from the earlier fixed Git object `1f5ee913cb321b456f8f446dda4f35cca7ee0df1`. Only its pure byte/hash helpers are used here.

The checker rejects an injective replacement view, an out-of-capacity view, an empty replacement, a duplicate view family and an unknown family. These are source-level integer controls; no native or Owner qualification is claimed.

Any future numeric failure must preserve the full planned population, original expectations, source, request, terminal and both complete streams. The producer captures the current case, actual clone geometry and in-progress gradient/hook observations before assertions. A failed new run does not alter the previous original168 results.
