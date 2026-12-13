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

The production profile grants build identity only. Fresh final-image numerical,
lifetime, empty-boundary and finite legacy executions have now passed the
explicit populations below. Original35 and public F64 remain separate pending
successor gates. A parent source inverse does not transfer an older executable's
numerical results. Canonical800 and default integrated1409 remain unchanged.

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

## Fresh final-image finite qualification

The retained [qualification summary](evidence/qualification.json) links each
original compact report by SHA-256 and identifies its authoritative process.
All runs below bind the source and ELF above; no parent acceptance is inherited.

| Population | Recipes | Calls or checks | Result |
| --- | ---: | ---: | --- |
| F32 add/sub/mul | 496 | 1,488 calls | PASS |
| F64 add/sub/mul | 512 | 1,536 calls | PASS |
| F32 division | 572 | 572 calls | PASS |
| F64 division | 588 | 588 calls | PASS |
| F32/F64 neg/abs/sign | 564 | 1,692 calls | PASS |
| F32/F64 eq/ne/lt/le/gt/ge | 916 | 5,496 calls | PASS |
| F32/F64 six classifications | 564 | 3,384 calls | PASS |
| Empty construction boundaries | 150 | 90 successes / 60 refusals | PASS |
| Finite legacy coexistence | 3 sessions | 1,494 checks / 423 frames | PASS |

The seven floating populations contain 4,212 recipes, 14,756 calls and 128,948
output words. Actual fixed Torch 2.15.0+cpu observations match all eleven output
fields. Their matrices plus controls undergo full independent physical replay:
32,969 frames, 32,954 complete Owner observations and 281 native children.
See [arithmetic, unary and comparison adapters](../../../tests/rankn_float_complete_v1/README.md)
and [classification adapters](../../../tests/rankn_float_complete_classify_v1/README.md).

Controls preserve 420 original refusal transactions, two additional mixed-dtype
rollbacks, 160 retained-view calls and 32 actual allocation failures with later
smaller same-process recoveries. The six original huge-empty constructors now
succeed explicitly and pass 18 original unary calls against the corresponding
records in the full 570-input reference. Their old error codes, new successes
and unchanged inputs remain in the reports; these calls are additional to the
14,756 established calls.

The separate [empty150 report](evidence/final-empty.json) includes all eleven
Torch fields, 84 retained-root views and 523 native frames / 666 complete Owner
observations. Its controller reads and checks the entire Owner data; an extra
independent empty-replay program was not run. Eighteen other inherited
nonempty/rank resource-domain differences remain explicit in its source suite.
The [legacy report](evidence/final-legacy.json) includes full independent replay
of 59,417,040 rollback bytes. These finite results do not replace original35.

The [source-profile report](evidence/all19-source.json) separately validates all
19 source profiles and negative CLI controls. It performs no native numerical
execution. The required full successor gates remain 33 original source gates,
1,124 public-F64 cases / 1,175 sessions, and 35 groups / 16,365 original cases.
Their preparation is underway; none is promoted from the finite results above.
