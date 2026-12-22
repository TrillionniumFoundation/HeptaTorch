# Nested F64 retained-gradient native qualification

This fixture extends the fixed Add/Sub/Mul binary candidate with explicit
retained public-gradient lifetime and Saved-transaction checks. Its HIA
candidate, compiler, linker, Owner implementation, wire protocol, process
supervisor, and native memory limit are the same pinned inputs used by the
81-case binary fixture.

## Case population

Each of the two independently built cold images must complete all 150 cases
in fresh original Owner sessions.

| Population | Cases per image | Required observations |
| --- | ---: | --- |
| Original binary fixture | 81 | Original fixed case order and expectations remain exact |
| Retained-gradient lifecycle | 63 | Three operations, seven shapes, three graph topologies |
| Retained Saved failure | 6 | Two rollback scenarios for each of Add, Sub, and Mul |
| Total | 150 | 300 native case executions across both cold images |

The seven shapes are scalar, `[2]`, `[2,2]`, `[2,2,2,2]`, `[0]`,
`[2,0,3]`, and `[16,16]`. The three graphs use a shared intermediate,
a flat Mul parent, and a shared-leaf diamond. Expected derivatives are
computed explicitly from dyadic F64 input values. Tensor arithmetic,
Saved validation, gradient accumulation, and object lifetime run in HIA.

## Retained-gradient lifecycle

The public operations are gradient get (91), gradient clear (92), enable
retained gradients (93), and query retained state (94). Enabling a tracked
leaf is an accepted no-op; a leaf does not acquire a retained nonleaf flag.
Enabling an untracked tensor must reject without changing the complete
Owner memory.

For each lifecycle case, the root and applicable intermediate nodes begin
without a public gradient. The fixture enables their retained gradients,
performs two backward calls with `retain=1`, and reads their accumulated
gradients. A repeated enable and every read-only query must leave the
complete Owner memory unchanged.

Leaf gradients accumulate in place, preserving the published gradient
handle. Retained nonleaf gradients accumulate through new bindings. The
fixture holds the previously published gradients and checks that their
values, Storage identity, and version remain unchanged after a later
nonleaf gradient is published.

Clearing the root and intermediate gradients removes their current
bindings while keeping retained-gradient enablement and already published
gradient handles alive. A final backward with `retain=0` creates fresh
nonleaf gradients and adds a third contribution to each leaf gradient.
Replaying the consumed graph must return the original consumed-history
error with an unchanged complete Owner memory.

Every case releases all public handles through the original release
implementation and requires the original empty-Owner audit before the
session exits.

## Saved failure transactions

For each operation, the fixture first executes a retained backward and
publishes the resulting gradients. It then mutates the earlier left
branch's tracked leaf through the existing no-grad mutation path. The next
backward must fail Saved validation with error 6, emit no partial result
records, and preserve the complete Owner memory observed after the
explicit mutation.

The batch case creates another valid retained graph with existing
gradients, then submits a valid backward followed by the stale backward in
one packet. Failure must roll back the entire packet, including any
gradient publication and leaf version changes caused by the valid first
command. Existing gradient handles remain readable.

## Execution and acceptance

The workflow is
`.github/workflows/hia-nested-retained-binary-native-qualification.yml`.
Before any native compilation, it checks the complete fixture and all four
Python program identities, compiles those programs with CPython, preserves
the original native contract, and executes the original SOURCE admission
and activation controls.

It builds the same 64 HIA units twice under the existing compiler and
linker conditions, prepares the original Owner probe, and executes every
fixed case against both cold images. The outer native fixture process
retains the existing 600-second timeout and 512 MiB address-space limit.
Each image also executes the original nine private-entry controls.
A failure keeps its original exit status and full retained diagnostics.

The whole-input forward/inverse records, complete HIA source-route review,
independent route verification, fixed population, and physical file roster
are committed beside this fixture. The initial publication schedules
actual execution; only the resulting original CI records can establish
which native gates passed.

## Capability scope

This package covers the existing depth-two, exact-shape F64 candidate with
at most 256 elements and rank at most four. It adds acceptance coverage for
retained gradients and rollback on that candidate. The allocator
exhaustion qualification runs in its separate fixed workflow. PyTorch
reference execution, broader DAGs, broadcasting, other dtypes, accelerators,
and the full PyTorch API remain separate work.
