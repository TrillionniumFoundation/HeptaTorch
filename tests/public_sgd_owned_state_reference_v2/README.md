# Public SGD lifecycle observations, format v2

This independent reference unit preserves the original24 recipes, the selected
16 owned-SGD recipes, and all five original schedules (64,64,64,64,32 steps).
It adds complete observation of public old/new state aliases, Saved unpack
outcomes and weak Storage lifetimes around every transient reset and final
release. No native result, expected numeric value, or HIA implementation is an
input to either official reference phase.

The old exact eight-field reader remains unchanged as `observations.py`.
The executable v2 reader requires exactly ten step fields, including
`state_lifecycle_before_reset` and `state_lifecycle_after_reset`.
It also reads every initial, pre-destruction and optimizer-gone capture and
every final release record. The declared population is five schedules,
288 steps, 576 per-step lifecycle records and 591 complete lifecycle captures.
These are planned counts until an actual reference run completes.

Each tensor record keeps all twelve original observation fields. Version,
TensorImpl and Storage identities, binary32 words and values are retained
without normalization. A Saved observation is either the entire unpacked
tensor record or the exact recorded exception type, message and traceback.
The reader does not predict which outcome or weak-lifetime boolean Torch
will produce. It verifies the capture's new public state against the same
step's actual optimizer-state snapshot.

The complete current published reference runner, returned-PROVENANCE bridge,
eleven official checks, private installation before/after inventory, real
Python argv and process-tree supervisor remain unchanged. The original24
numeric body and all ten observation helpers remain unchanged. The
lifecycle-enabled five-schedule `execute` function is preserved byte for byte.
Only its explicit observation schema and bound source list are extended here.

## Entry and pure reader

The workflow is `.github/workflows/public-sgd-owned-state-reference-v2.yml`.
Its input verifier is
`tools/ci/public_sgd_owned_state_reference_v2/verify_ci.py`.
The same private interpreter installation serves the original24 phase
(300 seconds) and five-schedule phase (730 seconds).

`run_reference.py` requires `--expected-contract-sha256`,
`--torch-python` and a fresh `--output`.
`reference_input_v2.py` is an independent isolated pure CLI. It requires the
actual reference directory, its complete report SHA-256, the complete v2
source-contract SHA-256 and a new output file. It launches neither Torch nor
a native executable. The after verifier checks its full receipt and rereads
the original records.

The workflow retains both the complete evidence artifact and a separate
compact artifact containing all observations, lifecycle records, process
streams, custody records, before/after installed-member tables, interpreter
copies and source bindings. The additional compact artifact omits the wheel
and installed directory; the complete artifact retains them.

## Current boundary

The source generator, all sixteen Python ASTs, six complete source inverses,
two legal synthetic formats and eighteen malformed-format controls passed
local source-only checks. The synthetic records are not actual Torch
observations. This new official v2 unit and its workflow have not run.
It makes no native or default-runtime qualification claim. Existing five-group
numeric diagnostics and original wire25 Version differences retain their
original scopes. The lost default batch64866 remains UNKNOWN and is not
replayed by this work.
