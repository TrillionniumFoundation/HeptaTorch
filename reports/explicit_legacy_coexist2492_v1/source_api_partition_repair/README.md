# Donor2492 source API and partition-order repair

This revision repairs two concrete source blockers in the explicit2492 donor and updates its four receiving lanes together.

1. The original parser returns exported names as `list[str]`. The constructor now retains that representation and removes only the redundant 59-byte decoding line.
2. The original partition checker records sorted imports. Only the two `owners.imports` expected arrays are sorted. The complete 88 unit records, all unit bytes, and both HIA sources are otherwise unchanged.

The atomic production change covers 38 files: 16 donor/standalone files, six main2817 source files, four main2817 cold files, and 12 grouped3104 files. All literal loader digests, active fixed-input maps, and affected whole-file inverse records follow the corrected physical source bytes. Historical failure evidence remains unchanged.

## Verification performed

- Root and independent reviewers read every changed file in full and checked its exact byte length and SHA-256.
- The donor constructor retains seven complete edits and seven protected helpers.
- The standalone builder/admission retain 12 and 24 whole edits; its workflow retains 16 edits and 84 positions.
- Main2817 retains its five constructor edits, five checker edits, and 12 source-workflow edits.
- Grouped3104 retains 13 source records, 170 edits, 171 positions, 73 protected definitions, nine workflow edits, 90 positions, and all 12 pin maps covering 797 occurrences and 453 paths.
- Cold2817 retains four source records, 26 edits, 27 positions, 11 workflow edits, 34 positions, and all 209 archive selections.
- Full forward reconstruction, recorded positions, positional inverse, and global inverse were verified against the actual original source bodies.

## Exact evidence scope

The explicit2492 candidate remains 7,757,912 bytes with SHA-256 `af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd`. Main2817 remains 9,213,149 bytes with SHA-256 `fa36c63961c39fb0937fbf7036363b45348ba9da2e05624468201eb9dce74cc9`.

The actual failed runs [50044295510](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50044295510) and [50048041562](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50048041562) are retained in full under `reports/ci_source_failures/`. Corrected Python and native execution is still required; source review does not confer runtime qualification.

## Separate main2817 blocker remains open

The actual main2817 source run [50051091298](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50051091298) and cold run [50052459224](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50052459224) exposed an additional parent-ledger interface error: main2817 calls a generic `rewrite` API with an HIA edit record that lacks that API's required `input` key. Their complete logs and source stderr are retained in the same evidence directory.

This donor repair does not claim to resolve that separate exception. The compatible parent-source API repair is being developed as the next main/cold revision. Full PyTorch qualification remains HOLD.

The complete production roster, root review, three independent reviews, and the lane-specific source inverse reports identify all immutable inputs and remaining execution requirements.
