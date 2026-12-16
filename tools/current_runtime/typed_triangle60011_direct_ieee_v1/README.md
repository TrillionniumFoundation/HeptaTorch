# Real two-operand raw16 gradient accumulation after direct2461

This source layer adds one private mapped accumulation function and changes
two complete existing functions. It produces2462 functions from the exact
frozen2461 source. It does not modify the original2461 files.

## Observed defect and native correction

The original direct104 producer completed104 graphs and832 backwards.
The exact artifact readback49734663547 confirmed88 original-model passes
and16 raw16 rejections. The first Half failure preserves the actual dense
gradient strides and Versions but returns0x7e01 where the old model
expected0xfe02. The difference starts during existing-gradient accumulation.

The frozen2461 prepare path copies every canonical incoming contribution
into an already-bound NOD gradient layout before running the original IEEE
pass. That makes two different real operand layouts appear identical.
For shape3x11, output/left strides1,3 and actual right strides11,1, the
original geometry helper yields inner extent1. After the premature copy,
it instead yields33 and selects a32-element vector prefix.

The new prepare function retains its entire validation and first/unbound
allocation-copy policy. Only its successful bound branch returns the
original canonical contribution without an extra copy.

The backward function changes exactly its two accumulation callees.
All first binding, gradient ownership, user-view layout, Version capacity,
single bump, public-token cleanup and error paths are recovered unchanged.

The new private pass delegates matching layouts to the complete old
`tb_ieee_accumulation_pass`. For differing layouts, it uses the original
inner-extent and IEEE priority/value helpers with the original operand
descriptors. It reads each input at its own mapped logical address, computes
the output's physical position within the real inner extent, and writes
through the original mapped store. An internal copy cannot change the
chosen scalar/vector policy.

The first pass remains read-only. The original version-capacity check
precedes the write pass; one original bump and the complete original
cleanup follow it. No Version is reset. No public format, user-view or
optimizer admission rule changes. Original20MiB/128MiB limits remain.

## Complete source admission

The apply interface requires the whole parent bytes and exact byte/SHA
identity. The reader reverses all nine original2461 changes, deletes the
exact21 old additions, and restores the fixed actual acquire2440 hash
c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e.
It then executes the whole original2461 patch again and requires exact
whole-source equality. A function count alone cannot admit another image.

The new two replacements and the complete inherited mapped clone have
explicit whole-function inverses. All2459 other parent functions remain
byte identical. The original IEEE pass itself is retained. Twelve complete
dependency bodies and13 original source files are pinned, including the
old dense-copy policy, original arithmetic geometry, load/store, IEEE
priority and backward body.

The complete final source gets the original SSA and call-closure checks.
All10 original Owner bodies and19 aggregate imports remain identical,
with the original source-framing proof. No new external runtime operation
is introduced.

## Qualification boundary

This package supplies native source and source admission. It has not
compiled or executed a native image by itself. The original2461 cold
compiler failure and the original104 model failure remain failures.

Qualification requires the complete corrected104/832 raw16 population,
all original3104 graphs and24832 backwards, full physical Owner replay,
the16 remaining old refusal commands and480 public noncontiguous-view
refusals, plus the unchanged original12 resource sessions on the same
new image. The separate operand-aware model readback preserves the original
observations and all original predicates; it does not transfer native
qualification.
