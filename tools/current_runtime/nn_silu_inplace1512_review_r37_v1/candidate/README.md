# Fixed SiLU inplace and grad-mode qualification

This namespace preserves 1,512 qualified F32 inplace and grad-mode cases: 1,376 SiLU inplace cases and 136 grad-mode cases. The unchanged saved reader also rechecks 1,008 Hard activation cases, 752 Mish/SELU cases, and 4,272 prior native wire sessions. The merged 1,760 activation cases and saved-wire replay are regression evidence; they do not add new numeric coverage.

## Run the complete entry

```sh
python3 -I -S -B tools/current_runtime/nn_silu_inplace1512_f32_v1/run.py --output /absolute/new/output
```

The output directory must be new. Four dependency namespaces must be present beside this directory: `abs_softplus_logsigmoid_joint_v1`, `nn_silu_f32_v1`, `nn_hard_activations1008_f32_v1`, and `nn_mish_selu752_f32_v1`. Their exact canonical tree and complete execution-index pins are embedded in `qualification.json`. Explicit `--joint-packet`, `--silu-packet`, `--hard-packet`, and `--mish-packet` paths are supported.

The entry verifies every packet file, runs the original four dependency restorers, reconstructs both original gzip archives, and runs `frozen-reader/verify_saved.py` with its original `config.json`. The reader is unchanged: 18,074 bytes / SHA256 e00fd028963cffb6cffe121f4b1816f624d1432b7b45bf18357fb28b18eb0202. Its configuration is unchanged: 7,438 bytes / SHA256 6fdc5e92817bdfa410640de404c56b478dd0ebe1d563ebba7fc494c4028b0109.

## Complete original evidence

The two original archives contain 129,853 regular data files and 3,082,773,469 original data bytes, plus their complete original manifests. All members, original order, modes, and historical identity records are preserved. Restoration uses new paths and records their current identities separately. Original paths are never repopulated.

The main gzip remains exactly 442,428,777 bytes with SHA256 b362f34a5ba0e34b38d25871d68a33e2ec46d8bdae6854e8f628b2d9e8de2ce9. The origins gzip remains exactly 41,253,671 bytes with SHA256 d8af14159b8f4dfa6855b273db291d268ea35af6e655bf717c79e9b45b329dae. Both are reconstructed with the original gzip level 1, empty filename, mtime 0, PAX tar format, and original member order. Whole compressed bytes must match these pins. The tested completion environment used Python 3.12.16 and zlib 1.3.1; another environment must reproduce the same pinned bytes to pass.

The separate public transport uses xz preset 0. Its compression choice does not change either original gzip, original manifest, reader, observer, plan, reference, comparison policy, or setup record. The previous preparation cancellation, stderr/stdout records, and source files are retained in `publication/`. Completed stages are checked by the new stage's actual byte and identity observations; cancelled tasks remain cancelled.

## What the entry verifies

- 3,272 frozen observer cases and 336,160 frames, including the 1,512 inplace/mode cases.
- 4,272 prior native wire sessions and 472,868 frames with exact request/response bytes.
- 3,857 current functions: 10 changed old functions, 10 added functions, and 3,837 unchanged old functions.
- Exact inverse of the 31-unit parent source, 32 current units, and two recorded cold builds with 32 objects and 33 compile/link processes each.
- All 14 original limits, 514 complete grad-mode triplets, and the two recorded native refusals.
- The complete original failed comparisons and all original frozen input bytes.
- Equality with the original saved PASS report, allowing only elapsed time and documented relocated-profile pins to change.

The public entry does not launch a native executable, Torch, or a compiler. It verifies the preserved qualification and cold-build evidence. This remains a limited F32 qualification; generic numeric-address safety, other dtype/alias contracts, source33, original35, and default promotion are not asserted. All 17 full-contract gates remain open. The full PyTorch rewrite is not complete.

## Current identity observation scope

The restore report's current identity checks cover packet and parent inputs, used local/shared atoms, restored auxiliary files, and both reconstructed original gzip archives. The scope is recorded explicitly in the report and asserted by the entry. Copied catalog/manifest content and the intermediate xz content retain their full byte pins; the scope statement makes no broader nine-field claim for these additional metadata/transport copies. The exact prior glue and prior complete packet index are retained under `publication/prior-entry-v1/`, with the whole-source inverse recorded in `publication/report-scope-derivation.json`.

## Interrupted entry attempts and verified stage resumption

The two earlier complete-entry attempts are retained as cancelled attempts under `publication/entry-attempts/`; their cancelled job status is not converted into a pass. The second attempt completed all four parent restorations and the exact original-archive restoration before it stopped during the unchanged scientific reader. `publication/resume_verified_stages.py` is the explicit staged verification wrapper: it validates the frozen successful stage controls and reports, rechecks every recorded current byte and nine-field identity, copies the original gzip archives and auxiliaries into a fresh output with distinct observed identities, and executes the byte-for-byte unchanged final verification body from the new public `run.py`. Its report identifies completed stages as reused. The ordinary `run.py` continues to provide the complete clean-output entry. The wrapper's execution result is separate evidence; merely including its source is not a qualification claim.
