# SGD closure grad-mode boundary

This isolated candidate fixes a source-confirmed training error in both the default Python frontend and the current r46 integrated frontend. SGD.step invokes its closure under the caller's grad mode. Under outer no_grad, the existing HIA request bridge therefore disables graph recording for closure-created operations. The fix imports the existing enable_grad context manager and scopes the closure inside the original session RLock. The context exits before the unchanged _snapshot and update branches. Return identity, original non-callable rejection before locking, and BaseException restoration remain required.

The default ancestor is c3b45d64de3c73eb4b6541c196a595ce08985635. The integrated r46 ancestor is exactly 20,596 bytes / SHA256 18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e, reconstructed through three complete original IEEE scalar edits. Its version-3 stateful SGD, momentum, Nesterov, option semantics, gradient ownership and update ordering remain intact. Existing Module and state_dict features are not counted as new work. Each optimizer candidate has exactly two complete literal edits.

## SOURCE execution

The included workflow invokes source_controls.py using isolated CPython 3.12 with site and bytecode disabled. The 34 controls cover 16 default and 18 integrated-r46 cases, plus two observations of the original defect. Both ambient grad modes cover return values, nested no_grad, closure-side mode changes, ValueError, BaseException, None, non-callable arguments, nested optimizers, thread-local isolation, and independent lock reacquisition. Two r46 cases take the actual stateful branch. Explicit collaborators isolate SOURCE update calls; these controls do not claim native Tensor execution.

The sealed hosted review actually replayed 205 predicates and whole-read 45 inputs totalling 659,184 bytes. CPython and native execution remain pending. Complete stdout, stderr and exit status are retained on failure. The original 2 MiB complete-or-index emitter is byte-identical and the full evidence directory is uploaded.

## Continuing native qualification

This SOURCE-first package is not the native completion endpoint. Shared retained-source recovery and two fresh 53-process cold builds are being prepared for the fixed 4f35983d r46 image. The independent SGD worker will run 28 fresh HIA sessions: two original-defect sessions and 26 candidate sessions with float32/float64 plain, momentum and Nesterov updates, exceptions, no-gradient updates, nested scopes and closure return identity. Complete Owner observation, transport frames, process exit, EOF custody and exact numerical values remain required. The truth-value worker shares the two cold builds with separate inputs and outputs. No historical qualification or external ELF identity alone grants current qualification.
