# Mixed graphs on fixed integrated activation1052

This independent gate targets the shared behavior of native LogSigmoid, Softsign,
Tanhshrink, SiLU, parameterized LeakyReLU and Softplus. The candidate owner is
`integrated_activation1052`; this directory changes no HIA or component gate.

The premeasurement cases include all 30 ordered distinct activation pairs, all
six orders of the three newly added operations, two full six-operation chains,
72 shared-prefix add/multiply diamonds, and 12 prefix-reuse/duplicate-edge
graphs. Across six actual input/seed layouts these are 732 graphs with two
backwards each. The layouts include dense singleton strides (1,100,2), empty,
direct leaves with signed zero/subnormal/Inf/NaN inputs, gapped offset views,
overlapping input/zero-stride seed views and channels-last views.

Every matrix node retains its gradient. The first published gradient aliases
remain live through the second backward, so checks must distinguish in-place
leaf accumulation from nonleaf retained-gradient replacement. Values, complete
shape/stride/storage/Version metadata, identity relationships and the original
input/seed bytes are checked.

An additional 264 mutation cases preserve the actual saved dependency rules:
Tanhshrink saves its hidden tanh result, while a downstream operation can save
Tanhshrink's public output as its own input. The real oracle must confirm each
declared allow/refuse outcome. 72 cases release public roots/intermediates
before backward. 24 command-packet controls test full Owner rollback after
valid allocations or input mutation followed by a stale-handle error.

The frozen contract declares 1,092 cases and 2,002 backward attempts, including
154 saved-version refusals and a successful fresh graph after every refusal.
Finite tolerance is fixed before native observation at relative 2e-6 plus
absolute 2e-7; NaN, infinity and zero classification/sign, and metadata remain
separate exact requirements. No single-operator PASS is transferred here.

Only the fixed full 1052 source and two separately admitted cold builds may
execute. Real Torch uses the original eleven provenance predicates, the
official wheel custody and an exclusive oracle process lock. All native
requests/responses and full Owner states are captured for separate physical
and numerical readback. Results will be recorded after actual execution.
