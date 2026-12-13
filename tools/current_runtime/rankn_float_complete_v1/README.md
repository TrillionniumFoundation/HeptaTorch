# Combined native floating runtime and empty geometry

This profile composes the complete classification1593 source with the frozen
two-function empty-geometry repair. It keeps the same 1,593 complete HIA
functions and public dispatch chain. The other 1,591 function bodies, including
all floating arithmetic, comparison and classification kernels, are unchanged.
The whole inverse restores every byte of the classification parent.

The implemented finite CPU domain includes F32/F64 add, sub, mul, true division,
neg, abs, sign, eq, ne, lt, le, gt, ge, isnan, isinf, isfinite, signbit, isposinf
and isneginf. Empty construction validates signed64 geometry, preserves the
left-to-right unsigned64 prefix-product overflow rule, and applies the existing
allocation limits only to nonempty tensors. This does not implement full dtype
promotion, general AD, out/in-place variants or accelerator backends.

## Actual build identity

| Item | SHA-256 or count |
| --- | --- |
| Complete source | 33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf |
| Partition manifest | 2b1680fd733800e7abe17167f866c35834db19d73ac8448445d32f5fc48752e1 |
| Native ELF | 80a620e5c8270e3d5577106617f619f1b82f5b62bce4c269c436e2833af5024c |
| Frozen profile | d522db81e87db3118afabe60bf26738d20712b6fe02c2312a5b50aeba23a231e |
| HIA functions / independently compiled objects | 1,593 / 30 |
| Complete source bytes / native ELF bytes | 5,073,303 / 6,459,392 |

Two fresh builds on ai395 completed with the pinned native HIA compiler and
linker. Each build reconstructed the complete ancestry, recompiled every object
and performed its own link. The unchanged complete build reader checked both
runs, their tool streams, stack budgets, object bytes and executable bytes.
The retained report is [evidence/remote-cold-pair.json](evidence/remote-cold-pair.json).

The production profile grants build identity only. Final-image numerical,
lifetime, empty-boundary, legacy and original35/F64 qualifications are separate
required executions. A parent source inverse does not transfer an older
executable's numerical results. The canonical800 source and default
integrated1409 build selection are unchanged.

## Reproduce a fresh native build

Provide the exact compiler and linker documented by
[integrated_is_set_to1317_v1](../integrated_is_set_to1317_v1/BUILD.md), and choose
an output directory which does not exist:

    python -I -S -B tools/current_runtime/rankn_current/build.py --profile float_complete1593 --compiler /absolute/compiler --linker /absolute/linker --output /new/output

The ai395 runs used CPython 3.14.4 with assertions enabled. Python only assembles
and verifies fixed source inputs and invokes the HIA native tools; the tensor
operations execute in the emitted native HIA image.

## Recovery and retained execution scope

The transient local execution environment reset during final-image testing on
2026-12-13. Its temporary build and test directories did not survive. Tests
without authoritative completion receipts remain interrupted/unverified.
No old report was recreated from a summary.

The classification HIA, derivation, composer and profile, plus this combined
composer, parent contract, profile and registry, were reconstructed from their
authoring inputs and verified against their previously captured exact SHA-256
identities. The two ai395 builds and all subsequent tests have new durable
process identities and fresh retained records. The original full target remains
2,590 native declarations, 688 derivative declarations and 17 subsystem
contracts; these finite kernels do not close those complete contracts.
