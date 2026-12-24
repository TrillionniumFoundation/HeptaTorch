# Original 35 source proofs on the unified 18c runtime

This package preserves and replays two completed source admissions against the
complete 4,171-function actual HIA map: the original 27 constructor functions
and the original R3 allocation-budget verifier. It includes all source inputs,
the frozen original proof outputs, and the independent constructor review.

Run with the Python standard library from a checkout:

```sh
python3 tools/current_runtime/original35_independent_domains_r46_v1/run.py --output /absolute/fresh/proof-run
```

The runner restores every file with its exact bytes and mode, then executes the
unchanged constructor and R3 controllers. Replayed controllers can read the
restored snapshot and Python's standard library; old host workspaces are
unavailable. This is source verification and does not execute tensor kernels.

## Preserved obligations

- All 4,171 actual functions remain present and ordered. The current HIA source is
  `364c12c7534b9f6c19feb16a06b5cf2ed34ab49103c1aff60a5e1a5c50ccb7b3`;
  its complete getw-normalized source is `4a52f1e73c4b98a8e8e6c42a17ba76f18ee7058250c2d52f02b96d0640da5ee1`.
- The original 27 constructor bodies, six ViewInfo roots and original constructor
  checker remain intact. Three helper relations, request-dispatch commutation,
  and three release callers carry complete inverses and their original-domain
  semantic comparisons.
- The R3 proof retains all 30 source-lock bodies, ten budget functions, the
  numerical bounds 112 and 16, and all six original negative controls. Only the
  old verifier's exact inventory-count guard is reversibly derived from 3,950 to
  4,171; its historical source lock remains unchanged.
- R3 dtype 0 covers every unsigned rank, shape, requires, own and allocation
  result. The allocation delegate has the same ordered effects and all six
  arguments. Concrete dtype 7 and 8 counterexamples prevent extending this
  relation to the additional dtype domain.
- Original GuardVM limits remain 4,096 steps and depth 128. The frozen independent
  constructor review contains five rejected whole-function mutations. That
  independent review is preserved in the archive; this runner reexecutes the
  original constructor and the R3 proof with its original six controls.

## Qualification status

Both replayed components have source-only qualification. The unified native
runtime is published in commit
`013c6c153c13857398ed7e3e0ac7b8f2a15514b9`. The original full 35-group
native qualification is still pending. The AsStrided and resource source gates
retain their F64 geometry admission failure. Production promotion and the full
PyTorch rewrite remain incomplete.

The archive preserves the original reports and their original path provenance.
Fresh replay reports identify the restored inputs and new output locations.
