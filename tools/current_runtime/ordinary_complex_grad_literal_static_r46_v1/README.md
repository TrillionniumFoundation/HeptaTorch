# Complex literal requires-grad admission

This package records a 23-byte change to the existing `_literal` guard: complex64 and complex128 join the two existing floating dtypes. The command97 encoding, dtype objects, payload, all other client methods, the shared scalar warning state, HIA source and existing image are unchanged. Command90 `requires_grad_` is outside this change.

The actual same-image checks use the fixed 1d25 image and the recorded uv Python/Torch reference. Five previously blocked overflow/warning groups contribute 20 observations. Seven explicitly new finite complex64/complex128 scalar, count, no_grad and overflow groups contribute 26 observations. All 46 candidate observations pass, with complete communication and Owner replay. The original canonical factory failure and one diagnostic-path comparison failure remain in the evidence. The latter was resolved by capturing a new reference at the actual observer path, without changing the comparer.

Run `python3 -I -S -B replay_local_static.py --output /path/to/new-directory` from this package. The CLI validates every package member, both complete client trees, the independent AST/full-source verifier, all raw authority files, full recorded frames and Owner states. It does not run Torch, the native program, compilation, SOURCE or cold construction.

`code/TRANSFORM.py` and `code/INDEPENDENT_VERIFIER.py` support exact region composition on a later canonical file: all bytes outside this one guard must remain identical. Global warning-control changes are thereby preserved. The actual 46 checks recorded here use the exact included candidate; they do not imply a new full SOURCE or all-gates qualification.
