# Typed triangle successor of the complete main2817 runtime

This package constructs the complete HIA successor from the frozen main2817 source and the original main2778/donor2487 inputs. The candidate has **2,877 functions**, **9,367,458 bytes**, and SHA256 `fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab`.

## Source changes

The complete inverse ledger records 15 whole-source transactions. Relative to the frozen fa36 parent, it changes 13 complete functions, adds 60 complete functions, and preserves the other 2,804 function bodies byte-for-byte. It retains every original function position and parameter/result/effect ABI. The canonical public-leaf return repair and the strict bound-gradient audit repair are included.

The new source gate recomputes all 73 affected functions: 578 basic blocks, 675 control-flow edges, 3,621 instructions including all 578 terminators, 4,924 SSA definitions, and 815 named call occurrences. The complete main graph has 30,909 named call occurrences. The independently reviewed program includes all 2,905 main/RNG/Owner functions.

The original partitioner produces 55 complete units with the original grouping limits: 3,600 assignment instructions, 1,000 blocks and 65 core functions. Its largest actual core unit has 3,590 assignments, 999 blocks and 65 functions. Grouping assignment counts and complete SSA instruction counts are separate fields.

## Complete physical source gate

`compose.py` executes the complete original fa36 checker and independently repeats the complete original parent constructor. Their full proofs must agree. It verifies all original constructor/checker/workflow inverses before applying the successor ledger, then recomputes the current call graph, strict SSA and complete original source partition gate.

`check.py` independently repeats the parent gate, positioned and global source inverses, every changed/added/untouched body, complete parameter/result/effect ABIs, strict typed SSA, graph and partition. It checks the actual Python CodeType values against the entire physical module sources before and after construction.

The original typed rule is retained with one explicitly documented addition: `int.rem.checked` uses the existing same-typed binary-integer rule without attributes. The helper provenance retains the entire old and current function bodies. The checker provenance contains the full parent/current checker inverse and all eight preserved original helpers.

Run the complete source gate with Python 3.12 and assertions enabled:

```sh
python3.12 -I -S -B tools/current_runtime/scoped_main_typed_triangle_v1/check.py --main reports/scoped_common2778_source_recovery_v1/actual50006093153/common2778.hepta --donor reports/scoped_complete2487_v1/candidate2487.hepta --output source-check.json
python3.12 -I -S -B tools/current_runtime/scoped_main_typed_triangle_v1/compose.py --main reports/scoped_common2778_source_recovery_v1/actual50006093153/common2778.hepta --donor reports/scoped_complete2487_v1/candidate2487.hepta --output constructed
```

The constructor retains all four complete input/parent/candidate aggregates, the current runtime source, all 55 actual unit files, the complete source manifest and every original producer file. The new workflow retains all fixed inputs, full proofs and complete stdout/stderr, checks inputs again, exports every proof byte, and requires a finalized evidence artifact. It retains the parent gate's 20-minute source step and 60-minute job limits.

## Qualification

The package has a structural source contract in `source-contract.json`. The separate functional work uses `functional-contract.json`; the structural gate does not assert a complete functional population or native runtime qualification.

The saved canonical-return and global-audit counterexamples, strict malformed-binding controls and complete source models remain separately identified in the reports. The original eight auxiliary trajectories, all 3,104 typed graphs and their 24,832 backwards, lifecycle/resource populations, new-image cold builds and actual native processes require their own complete evidence. The original auxiliary population has 48 typed backwards, using indices 0, 1, 4, 5, 6 and 7 in each of eight cases.

All source-gate outputs retain `source_only=true`, `functional_qualification=false`, `runtime_qualified=false` and `public_qualification=HOLD`. Existing fa36 or explicit2492 native results are identified by their own complete source and image hashes. This successor does not change the repository's public PyTorch qualification registry.
