# Raw SavedOriginal220: fixed16 official reference

This independent reference captures the exact sixteen inputs and both final-release orders frozen for wire220. Public unpack returns `owner._saved_other` from a real `MulBackward` SavedVariable, without detach, clone or metadata rewriting. The earlier Saved219 reference explicitly detached the public result; it remains separate.

## Complete observed lifecycle

Each case constructs the ordinary noAD root from the original complete Storage bytes, shape, strides and offset. The constructor's existing `as_strided(...).detach()` helper is unchanged; it establishes the input root and is not public Saved unpack.

Two independent Saved owners retain the source. The common sequence covers repeated public acquisitions, dropping every public role while both Saved owners remain, obtaining the public Tensor again, dropping one Saved, mutating the original, observing two stale-Version accesses, releasing the stale Saved, saving the current Version, dropping all public roles again and obtaining the source again. Eight cases release Saved last; eight release the public Tensor last. The complete native16 input JSON, including its release-order map, is unchanged.

All seventeen snapshot fields and the four directed public relationship fields are retained. Separate raw fields record TensorImpl addresses, StorageImpl addresses, Python object IDs, weak-reference observations and Storage expiration. No expected identity, Version, layout or weak-liveness result is supplied to Torch. All failures retain their complete traceback and partial records.

The planned population is 16 cases, 304 common checkpoints, 392 common snapshots with 6,664 fields, 160 directed relationships with 640 fields, 128 Saved events and 80 public accesses. These are source-derived denominators, not actual successes.

The nineteen checkpoint labels are inherited schedule identifiers. In particular, `check-after-GC-rollback` does not mean Torch executed the native invalid transaction: native rollback/protocol controls remain separate in the frozen native16 producer and replay.

## Identity and scope

Within one reference case, TensorImpl observations can establish identity across the Saved-only intervals. Python `is` remains the original public relationship field; it is not replaced with TensorImpl equality. A Python object's numeric ID is not treated as a durable tensor incarnation after its lifetime ends.

HIA uses a descriptor node plus an incarnation UID, retains the actual Tensor row under Saved ownership, and publishes a fresh public handle generation when no public references remain. Cross-implementation comparison must use complete identity relations and lifetimes, rather than compare unrelated numeric addresses. This package does not predeclare equality.

The pinned SavedVariable.cpp retains the original Variable for a saved input that is not an output, or is a leaf. Without hooks, unpack checks the captured Version before returning that retained original. Exact source inputs already published in this repository are:

- `tools/current_runtime/typed_saved219_v1/upstream/saved_variable.cpp`: Git `60587f7634cf2d82dac80a425d99caf028a15bc3`.
- `tools/current_runtime/typed_saved219_v1/upstream/saved_variable.h`: Git `3b02a28b435e29177a0cd730fe211fddeb94b1b3`.

The actual oracle remains the repository's locked official CPU Torch 2.15.0 wheel. Source reasoning does not replace its pending measurements. This finite domain excludes differentiable views, Saved hooks, accumulator restoration, forward AD and general autograd restoration.

## Reproducible execution boundary

The workflow is `.github/workflows/typed-saved-original220-reference.yml`; the eight other execution files are under `tools/ci/typed_saved_original220_reference_v1`. Exact parent checkout/upload actions, private interpreter preparation, strict lock, all 12,567 wheel members before and after, and four 900-second supervised processes remain unchanged.

The receiver checks every process stream, staged source, fixed row, complete original observation line, all seventeen fields, every directed relationship value and the complete record census. The summary transports each original UTF-8 observation line without regeneration. Full primary and compact artifacts retain all original records and errors; installed Python/Torch bodies remain in the full primary artifact.

Hashes are staged without a cycle: plan/support and observer; worker and collector; reader; summary; then workflow. The workflow pins all eight source/input files, eleven existing dependencies and the published HIA source. Actual run IDs, observations, reports and comparisons remain unbound.

The local source-only checker has completed: nine execution leaves, all twenty inputs, fourteen Python sources plus the inline source checker, nine shell bodies, six whole derived-file inverses, and the exact common lifecycle order of the unchanged native16 implementation. It imported no Torch or product module.

No official reference, source gate, compiler, native process, workflow dispatch or ref update was performed for this package. Original native16 results remain separate, and broader Saved/Version coverage remains open.

## Root source review and current branch binding

Root read all complete new observer/worker/collector, strict reference-reader lifecycle and custody logic, summarizer and original static checker. The complete 18,487-byte recipe and 15,188-byte native OriginalRun match the just-published native16 execution sources. All six full source derivations were independently checked in both directions, including each intermediate full-file hash and exact inverse spans.

The [root complete review](root-complete-review.json) binds 34 existing/proposed bodies totaling 9,266,383 bytes: 25 existing paths and nine new execution leaves. The actual workflow uses 20 full input bodies plus its own trigger. The [original full static result](static-result.json) is from the actual b1903b exit-0 run of [the unmodified checker](check_reference16.py), not a root claim of product execution. All original source text, failures and code derivations are retained in [the complete review](complete-review.json) and [master](master.json).

The private root-construction detach remains unchanged; public SavedVariable unpack directly returns its saved Tensor. Raw pointer/Python identity values remain within-run observations. All planned counts remain planned until the original push run supplies its full actual observations. No earlier detached219 result qualifies the raw220 contract.
