# Complete original training diagnostics

This isolated candidate repairs two omissions in the existing public terminal emitter. It does not alter the workflow run currently executing from commit 3b84f3c88f16295ee29aa0de4a888ec7c9dbe57b.

The original training supervisor stores a complete traceback in its top-level `error` field and stores each complete saved process receipt in `complete_original_runner`. The old emitter does not select the first field and does not use the second receipt to select failed training processes.

The candidate adds the complete `error` value to the existing selected fields. It retains each selected `complete_original_runner` object without selecting or rewriting any of its nested fields, including future unknown fields. Its new failure selection follows the actual original training process requirements: process start, zero exit, both stream EOFs, cleanup completion and empty stderr. Missing required receipt fields also retain the incomplete receipt for diagnosis. A clean successful original runner remains unselected.

There are four exact literal changes. Only the `projection` function body changes; the other six original function bodies, all existing rejection selection, complete file reading, framing, credential filtering and byte budgets remain byte-for-byte unchanged. Complete selected fields still pass the existing whole-projection credential and size filters. A rejected projection remains explicitly omitted in full; the original artifact remains the source of the complete report.

## Evidence

`fixed-input.json` binds the actual original emitter, the original training supervisor and the original process supervisor. `derive-emitter-retention.js` performs 59 bounded source checks and emits the candidate, a complete forward/inverse component, and its complete generation return. `complete-forward-inverse.json` contains the complete before, after and restored source text, all four literal changes, and every original function identity. The saved input was read back and parsed before a second complete replay; all three complete outputs were identical.

These are source derivation and static interface results. They do not establish CPython, HIA, native or Torch execution.

## Executable SOURCE controls

`run_source_controls.py` loads and executes both complete fixed Python modules when run. Its 34 finite SOURCE controls cover legacy projection equality, complete training error and unknown runner fields, clean and rejected runner receipts, real report-file reads, complete Unicode chunk transport, and unchanged whole-projection credential rejection. Synthetic receipts are explicitly labelled; they are not native results.

Run in a checkout with a fresh output directory:

```sh
python3.12 -I -S -B continuation/public_diagnostic_retention_v1/run_source_controls.py \
  --original continuation/public_diagnostic_retention_v1/original-emit_public_diagnostics.py \
  --candidate continuation/public_diagnostic_retention_v1/emit_public_diagnostics.py \
  --output "$RUNNER_TEMP/public-diagnostic-retention-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
```

The control script saves every complete control record and actual console stream. Its actual execution is pending CI. The candidate, controls and evidence are stored only under this continuation directory; applying it to the production emitter requires the corresponding workflow fixed source identity to be updated together.
