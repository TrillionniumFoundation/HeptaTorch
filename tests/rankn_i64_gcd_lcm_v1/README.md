# Actual Torch and native I64 gcd/lcm gates

The original full 2561-case input route is preserved in `cases.py`, `reference.py` and `collect_reference.py`. It inherits all 2559 I64 bitwise tensor recipes and adds a 441-element extrema Cartesian tensor and a 1024-element seeded random tensor. The first local actual Torch process terminated with SIGFPE (-8), before the native gate could run. See `evidence/local-cold-and-interruption-v1.json`. No full-population numerical pass is claimed.

## Focused returning-domain successor

`focused_cases.py` retains ranks 0, 1, 2, 4, 5, 16, 32, 63 and 64; mixed/layout/alias cases; every selected rank's empty and incompatible cases; explicit wrap samples; and the two added vectors. Every physical occurrence of INT64_MIN is explicitly replaced by INT64_MIN+1. Shapes, strides, offsets and operand relations are unchanged. This is a separately named and hashed input population, not a reclassification of the failed original run.

`collect_focused.py` executes the actual fixed Torch producer in a separate isolated process and preserves both streams, process status, input/source identities and reference rows. Three loaded Torch files are authenticated against the official wheel inventory before and after collection. This is a three-file identity scope, not a complete installed-package custody qualification.

`qualify_focused.py` runs the actual cold HIA ELF in batches of 16. It calls the original complete numerical and physical-layout assertions, verifies entire input owned regions, independent result Storage/Version ownership, release and geometry reclamation, all original lifetime predicates, same-frame chains and the complete original refusal_cases function. Real allocation refusal is measured in a 56 MiB native child and followed by successful small-result recovery. Complete Owner images are compared using the original predicates and retained in compressed form.

## INT64_MIN returning values and signals

`probe_boundaries.py` makes 40 actual Torch calls from 20 ordered scalar pairs, one new Torch subprocess per call. Normal returns supply the exact expected native bytes, including negative gcd returns. SIGFPE is retained as an upstream failure without a result; it never increments numerical parity. Native behavior for those signal inputs is checked only against the explicit safe signed-remainder policy.

Every corresponding native scalar case still uses the complete original numeric/physical Owner assertions. Failed value comparison fails the gate. Separate process streams and receipts identify each upstream signal. Core dumps are disabled in those children to keep the retained evidence bounded; their actual signal exit remains unchanged.

## Cold-image identity and CI

`build_binding.py` requires the exact signed composer, recomposes the complete fixed common2711 parent, compares every aggregate byte and source-admission field, then invokes the unchanged complete image16 application reader over the current objects, source units, input inventory, process streams and ELF. The current source and ELF hashes must come from the actual current cold run. `build-lock.json` is historical unsigned-variant evidence only.

The independent workflow `.github/workflows/hia-i64-gcd-lcm.yml` executes the existing nine prerequisite stages, cold builds common2711 and signed common2719, installs the fixed CPU Torch wheel in a fresh interpreter, runs the focused population and isolates the MIN boundary calls. The signed candidate has now passed the local focused 135-case / 270-call native gate (588 frames, 709 Owner observations, 95,766,288 rollback bytes compared) and the boundary survey (37 matched normal returns; 3 retained signals; 20 rows / 19 unique pairs). The complete hosted five-build workflow is a separate execution claim and remains pending until its actual run succeeds. See `evidence/signed-local-actual-v1.json` and the four unchanged raw reports beside it. The workflow retains the full attempted evidence even on failure.

The scope is finite CPU I64 behavior and the specifically observed MIN return domain. It does not accept full dtype/device contracts, upstream crashing cases, all historical numerical gates, or the whole PyTorch rewrite.
