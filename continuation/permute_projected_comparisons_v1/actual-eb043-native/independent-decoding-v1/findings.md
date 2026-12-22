# Original eb043 Permute54 comparison evidence

This package decodes existing evidence only. It makes no native or Torch call and does not change the original gate or comparison rules.

- Original run: 51144234769; job: 157947631254; commit: eb04392969a4d2bd13e46f521156f6809005a1e3.
- The native owner captured the terminal once. This review reads only its nine immutable saved parts. No job-log endpoint was requested by this review.
- Complete original terminal: 5,566,805 bytes; SHA256 02dc2c2cc47def2c6d6313f02ef43d1d907116fd50b7a34c7d85c7f7ef8a7d60.
- All 108 console parts reconstruct the exact original projection: 3,533,081 bytes; Git blob ea6917688a1528f7052c25f3f05ee9d45aebe771; SHA256 6597a4f2efd8ecff050b98daf1f7f6d5f4af19d7bd96f6affb5525d364f2a07b.
- Two log lines contain U+FEFF before their timestamp. The decoder accepts that container prefix only; all payload hashes and bytes remain exact.

## Original result

The original report and comparison envelope both say SEMANTIC_DIFFERENCE_OBSERVED. The retained report has original_primary_present=false and original_complete_primary=null; the later workflow's original match-only assertion still fails. This diagnostic report does not grant numeric qualification.

Of 54 original projected comparisons, 28 have equal=true and 26 have equal=false. The two cold images have identical sets of 13 differing cases. All 27 native projections agree between cold a and cold b; both copies of each Torch projection also agree.

The complete difference list has 152 leaves: 104 retained-gradient stride leaves and 48 root-gradient version_decimal leaves. No other field in the retained complete projections differs. These counts include the same observed fact repeated in the original backward-operation and final-gradient records; they are not counts of independent numerical failures.

For ordinal 5 (float64-rank2-swap), the retained v0 gradient stride is native [1,3] and Torch [2,1], while root gradient Version is native "0" and Torch "1". No value, tolerance, address, stride or Version was normalized.

## Per-case original results

The following table applies identically to each cold side. The final column counts complete original differing leaves for that side.

| Ordinal | Original name | Original equality | Difference leaves |
| --- | --- | --- | ---: |
| 0 | float32-original-swap | equal | 0 |
| 1 | float32-original-negative-tracked | equal | 0 |
| 2 | float64-scalar-empty-axis-list | equal | 0 |
| 3 | float64-rank1-identity-tuple | equal | 0 |
| 4 | float64-rank1-negative-raw-bits | equal | 0 |
| 5 | float64-rank2-swap | unequal | 6 |
| 6 | float64-rank2-negative-axes | unequal | 6 |
| 7 | float64-rank3-mixed-negative | unequal | 8 |
| 8 | float64-rank4-mixed-negative | unequal | 10 |
| 9 | float64-empty-rank1 | equal | 0 |
| 10 | float64-empty-rank3 | unequal | 2 |
| 11 | float64-empty-rank4 | unequal | 2 |
| 12 | float64-existing-noncontiguous-view | unequal | 6 |
| 13 | float64-offset-view | unequal | 2 |
| 14 | float64-two-permutes-repeat-backward | unequal | 6 |
| 15 | float64-three-permutes | unequal | 10 |
| 16 | float64-clone-then-permute | unequal | 6 |
| 17 | float64-plain-offset-noncontiguous | equal | 0 |
| 18 | float64-plain-overlapping-view | equal | 0 |
| 19 | float64-tracked-256-elements | unequal | 6 |
| 20 | float64-plain-257-elements | equal | 0 |
| 21 | float64-permute-no-saved-value-mutation | unequal | 6 |
| 22 | duplicate-axis | equal | 0 |
| 23 | axis-positive-out-of-range | equal | 0 |
| 24 | axis-negative-out-of-range | equal | 0 |
| 25 | axis-count-mismatch | equal | 0 |
| 26 | scalar-requires-zero-axes | equal | 0 |

## Complete deliverable

complete-projected-comparisons.json.parts-manifest.json binds all six physical UTF-8 parts of the unchanged original projection. complete-analysis-return.json retains all 54 result rows, every exact differing path and both original values, all 27 cold consistency checks, all 108 original transport-part identities and marker line positions, the original source/image envelope and the exact step-66 failure traceback.

decode-and-analyze-original54.js and complete-analysis-input.json reproduce that complete analysis from the already saved original terminal. complete-analysis-return.json preserves the original declaration pins and qualification boundaries. The original 773,295,718-byte unprojected diagnostic report is identified by the original projection but was not downloaded or reconstructed by this review.
