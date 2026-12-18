# Original F32 nonleaf16 strict entry review

This review preserves the complete original 16-case F32 suite and its strict fixed Torch reference. It grants no new candidate numerical qualification.

The original population is rank 5 and 64, sigmoid and tanh, prefix and suffix graph layouts, and public backward 57 and 58. Each candidate must preserve all 192 tensor snapshots and all 14 fields (2688 exact comparisons), both backward cycles, held gradients, after-free behavior, full Owner endpoints and terminal release. The old3348 result remains 8 tanh cases with 72 exact-word differences.

All31 frozen native source files and all22 reference source files were read in full and checked against their fixed digests. The JavaScript source check actually replayed 12 whole-file forward/inverse chains containing 60 explicit edits. `check.js` exports the `verify(input, C)` function used by the V8 check; it requires the complete fixed sources named in `complete-input-map.json` and the UTF8/SHA helpers. It is not an independent Python or native CLI.

The selected H evidence contains original full-file hashes for the existing reference and complete reads of the source index and native probe. It does not substitute for the complete physical-reference reader required by the actual gate.

For a new successor, all31 native source files and the original supervisor/process may stay byte-identical. The outer controller's exact candidate identity and the comparator's entire old3348 cold/source prefix require explicit whole-source inverses to the new complete paired admission. All remaining reference, process, population, numerical and Owner checks must remain unchanged. A source or cold PASS does not replace the strict comparator, and a comparator exit1 must remain an actual failure.
