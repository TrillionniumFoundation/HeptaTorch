# Mixed-provenance terminal Add: native implementation in qualification

This opt-in successor adds a real two-parent Add node to the exact qualified
2230 mixed-view image. It uses opcode **2301**, wire version 1, and Owner family
**224**. The inherited opcode2300 / family223 path remains complete and unchanged
behind exact aliases. The 2,280-function source has 6,996,565 bytes and SHA-256
91bab619a4947b9d04203e29448d50c5b64d7099823a788c07b3967504ddd790.

Complete source composition and typed SSA checks have actually succeeded.
This commit does **not** qualify the new native numerical behavior. Its first
cold build is running independently; fixed-Torch collection, new physical gates,
full raw replay and all original88 same-image regressions remain required.

## Observed blocker

Four actual cases on frozen2230 cover Half and BFloat16, one shared leaf and
two distinct leaves. Each creates four alternating217/220 views. Both legacy217
Add and the previously unimplemented mixed action12 return status7, with the
entire Owner unchanged and final child exit0: 58 frames and132 Owner observations.
These observations establish the missing capability, not successful Add math.

The first probe used the wrong BFloat16 dtype15. It completed both Half cases,
then failed at the BFloat16 constructor. Its failed producer, report and authority
are preserved separately. The corrected producer uses actual dtype6 and executes
all four cases. Source-stage failures from a wrong ancestor path and an emission
variable shadow are likewise retained. Neither was a native numerical result.

## Native contracts

Add has operation1, real parent slots48/56 and enabled edges72/80. Its own64-byte
graph Hold stores distinct magic, schema1, self identity/incarnation and both
parent identities/incarnations. Both complete input chains retain original217/220
provenance. Add is terminal: nested Add and view-of-Add remain rejected.

For a shared leaf, native HIA copies both seeds, propagates each branch to its
actual common ancestor, merges there once and propagates the common tail once.
For distinct leaves, both contributions are computed before either leaf commit.
Each unique leaf is committed once. Original temporary-gradient roles, public
gradient retention, gradient clearing, Version increments, finish-command and GC
remain explicit. A later error rolls back the entire Owner, including an earlier
leaf commit in the same frame.

First-gradient Version follows the original217 policy: direct distinct-branch
fan-in at a leaf uses Version0; a common view tail, including duplicate-parent
Add, uses Version1. Distinct-leaf branches use their view-tail policies. These
implementation decisions still require fresh-Torch comparison; they are not
inferred from successful220 qualification.

The Add descriptor has a separate complete two-parent branch. Its destructor uses
the full frozen ordered-release body: release its Tensor/geometry with both
parent edges live; release each edge once, including twice when slots identify
the same parent; then release Saved and all four graph Holds. The Add Hold
survives to that final Hold release. Stable leaf/gradient checks are not inserted
into two-phase reference updates or scratch/GC audit transients.

## Bounded input domain

Inputs are canonical positive-contiguous rank5..64 Half/BFloat16 mixed view
chains of depth1..8 and count2..262144. Distinct leaves have independent Storage
and Version objects. The first Add implementation accepts finite operands,
seed, prior gradients and results. Nonfinite forward output or accumulation is
an explicit status7 scope refusal with complete frame rollback. The inherited
2300 IEEE path is unchanged; finite seed is not assumed to prevent overflow.
Retain-graph must be true. No lower-rank, empty/scalar, arbitrary-stride,
nested-Add, general-DAG or retain-graph-false qualification is claimed.

## Reproduction

Keep the complete frozen2230 source and sibling source-admission, the exact2191
ancestor, and all recorded ancestor sources available:

    python3 -I -S -B tools/current_runtime/cross_family_add_v1/compose.py \
      --ancestor /absolute/exact2191/native/runtime.hepta \
      --parent /absolute/exact2230/composed/aggregate.hepta \
      --output /absolute/fresh/add2280/composed

The composer reexecutes all2230, role-repair2230, 2228 and2191 inverses, retains
all20 replaced gateway bodies as aliases, compares all2210 other parent bodies,
reverses every complete adapted Add helper, resolves dependencies, and checks
all new/changed typed SSA. It also checks the complete transitive Add-header
closure for descriptor recursion.

    python3 -I -S -B tools/current_runtime/cross_family_add_v1/build.py \
      --runtime /absolute/fresh/add2280/composed/aggregate.hepta \
      --parent-build /absolute/exact2191/fresh \
      --parent-inventory /absolute/exact2191/fresh-build-inventory.json \
      --support /absolute/source-checkout \
      --compiler /absolute/stack-module-compiler \
      --linker /absolute/generator-session-linker-image16 \
      --output /absolute/fresh/add2280/cold-a

The builder derives the complete frozen2230 builder through seven reversible
changes. All original527 ancestor, source, tool, compiler, object, stack,
process-stream and custody checks remain. It also binds new authoring files and
complete source-admission. The separate actual build coordinator runs the frozen
full2230 custody reader before and after construction. Construction never
transfers old88 runtime PASS.

The latest main protocol files were read at
da4f4e2b1b1e0aee6536f75d1752ec7fe900d655. Triangle2305 is a function count:
its actual opcode is60010. Captured owned-SGD reuses opcode72/kind3/mode1; the
existing partial extension registry covers225..229. The reviewed selectors do
not allocate2301 or family224. That partial registry is not treated as proof of
repository-wide opcode coverage. The exact source dispatcher is independently
checked during composition.
