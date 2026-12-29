# Fixed Module-gradient lifecycle qualification, v2

The plan fixes 187 cases per client, 374 total. `FROZEN_INPUTS.json` binds the complete runners, unchanged case plan, upstream contract/reference, client repair recipe, and the original v1 test/correction evidence before the first v2 native execution. Each case uses a distinct real native process and preserves complete request/response frame bytes, EOF, exit status, stderr, cleanup observations, versions, storage lifetimes, and the original image pin.

The full command, observed baseline and client-repair results, upstream provenance, and complete capture archive are documented in `tools/current_runtime/integrated_module_gradient_r54_v1/README.md`.

The v1 suite remains immutable. V2 corrects only the native public-handle expectation after a caller explicitly releases its wrapper and records additional observed state before asserting. `CORRECTION.json` explains the observable reference distinction; `INVERSE_CHECK.json` proves the exact original test is recovered by reversing these two changes. Case membership and all numeric/lifetime assertions remain fixed.
