# Independent official owned-SGD observations

This source-only package prepares two separate official PyTorch observations.
No native executable, native result, HIA implementation or expected numerical
value is read or executed by either reference process. No reference result has
been recorded for this package at publication time.

## Two denominators

The complete existing 24-case optimizer probe is retained byte for byte. The
future owned-SGD native group selects original indices 1–13, 15, 18 and 19:
16 cases. All 24 official cases are observed; the other eight cases are not
silently credited to the new native group. Existing complete observation
helpers preserve exact binary32 words, Tensor/Storage identity relationships,
gradient/state presence, geometry and actual Version counters.

The second process observes the five complete schedules that produced the
original explicit-state momentum Version differences. It uses the same
initial binary32 parameter, generator seeds, gradients, optimizer options,
zero-grad setting, arithmetic order and iteration counts.

| Schedule | Steps | Seed | Momentum | Dampening | Weight decay | Nesterov |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| cross-frame-SGD-momentum | 64 | 2731 | 0.9 | 0 | 0 | false |
| cross-frame-SGD-dampening | 64 | 2731 | 0.9 | 0.2 | 0 | false |
| cross-frame-SGD-nesterov | 64 | 2731 | 0.9 | 0 | 0 | true |
| cross-frame-SGD-momentum-weight-decay | 64 | 2731 | 0.9 | 0 | 0.04 | false |
| owned-v2-300-prefix-SGD-across-capacity-growth | 32 | 8237 | 0.9 | 0 | 0.07 | false |

There are 288 observed steps. Each uses learning rate 0.02, binary32 values,
`foreach=False`, `fused=False`, and `zero_grad(set_to_none=False)`. The exact
binary32 rounding of scalar options is frozen in plan.json, as in the original
schedules. Every initial state and every after-zero, after-backward and
after-step state is retained. The prefix schedule preserves the original two
native capacity-growth requests in the plan; the official probe records their
original three-element tail reference values. Native capacity/lifetime checks
belong to the independent native group and have not run in this reference unit.

## Public state and true owned state

The original explicit-state API exposes a public state Tensor before the first
optimizer step. Its old 283 Version differences remain OPEN and unchanged.
The proposed native owned-SGD group instead uses actual optimizer object
commands 71–79; a private momentum buffer is created lazily by the first step.
No public Version is rolled back to imitate that behavior.

For the future four long native schedules, the old two-element public prefix
becomes parameter plus one inert empty public placeholder. For the 300-prefix
schedule it is parameter, that placeholder, and the original 298 empty padding
Tensors. The real momentum buffer remains an Optimizer-owned root outside
that public prefix. This is an explicit new API mapping, not a claim that
physical allocation or public state identity is unchanged from the old API.
No successful short recipe substitutes for any of these 288 steps.

## Original official installation and evidence

The workflow retains the complete existing remote-URL installation block:
CPython 3.12 on Linux x86_64, fixed torch 2.15.0+cpu, fixed wheel digest and
support requirements, strict empty import streams and unchanged raw provenance
predicates. The actual original process-tree supervisor enforces 300 seconds
for the 24-case probe and 730 seconds for the five-schedule process. Each actual
child records its true operating-system argv, PID, interpreter, wrapper and
loaded target. No sys.orig_argv assignment or synthetic process identity is used.

The ten original observation helpers are copied without body changes. The new
transparent runner wraps only the original execute call with complete raw
custody capture. All eleven original provenance predicates and all 12,567
official installed member files are read before and after each child. The
parent and child interpreter bytes, original inputs, maps, stdout/stderr,
process results, observations and complete file census are archived. The
existing pure custody predicates are invoked unchanged; only the explicit new
wrapper invocation is bound by the new outer reader.

The separate CI input reader verifies every source before and after, parses
every Python input, rechecks complete whole-body namespace/helper inverses,
and then rereads both original processes and all their physical records. All
failures and partial observations are retained. An observation-only PASS says
nothing about native numerical agreement, the default application or full
35-group acceptance.

## Entry point

Run `run_reference.py` with isolated unoptimized CPython 3.12, the frozen
source-contract SHA, a private reference interpreter prepared by the exact
workflow, and a new output directory outside the checkout. The workflow uses
`-I -S -B` for its stdlib supervisor; each original reference child uses the
original private interpreter and `-B`, with the original clean three-variable
environment supplied by the unchanged process supervisor.

The repository's original probes, current35 records and comparators are not
modified. Numerical comparison of the five long native schedules must later
use the complete original Torch `isclose` predicate at its original tolerances;
all metadata and Version relations remain exact. This package neither masks
nor normalizes any observed field.

### Explicit cache initialization after the retained environment failure

The supervisor still spawns the exact original three-variable clean environment.
The wrapper records that real initial process before importing Torch. It then
assigns only `TORCHINDUCTOR_CACHE_DIR` to the new result's absolute
`reference-custody/torchinductor-cache` path and records the initialized process.
No CPU capability setting is introduced. Import, numerical execution, and the
final pure reader must preserve the entire initialized process record, including
every environment key; unexpected additions, removals, or changed values fail.
Actual post-import and final dictionaries are retained before the relevant checks.

Run 49469832408 passed all eleven original provenance checks, then failed before
any numerical recipe at the old requirement that the post-import environment
still equal the initial three-variable environment. That failed wrapper did not
save the changed environment dictionary, so its precise changed keys remain
unknown. The frozen official cache helper independently demonstrates a cache-key
assignment; it does not prove that this was the only side effect in that run.
This source successor is not a new official-reference or native success.
