# Retained leaf layouts at every rank 5–64

This package supplies 240 new literal F32 layouts for the actual common2699
retained-gradient repair. It combines every rank from 5 through 64, two
non-overlapping layouts, and both a retained view and a direct-leaf clone.
Every input has six logical elements on two active axes. Dense cases use active
strides `(1, 3)`; layouts with holes use `(2, 9)`. The remaining singleton axes
include zero and noncanonical strides. Storage offsets vary from one to three,
and the physical words include signed zero, finite values, NaN and infinities.

The new population has SHA-256
`7daca4418dc885183d3e3321f376330760d7cb7f5497bc3c11c6127b1c2dadd3`.
These recipes test every stated rank, not every possible layout at each rank.
The implementation's inherited 256-element leaf limit and non-overlapping
layout restriction remain in force. The original eight-case population is
unchanged and has its own separate qualification.

## Original predicates retained

`reference.py` executes the complete original actual Torch collection function.
The original reference lifecycle is specialized only for this population's
namespace and counts. `adapter.py` preserves the whole original case engine,
actual numeric and gradient comparisons, graph and Version observations,
storage lifetime checks, request/response decoder and complete Owner replay.
Every specialization has a complete source inverse. Numerical results and
gradients are computed by actual Torch and native HIA, respectively.

Every case executes five `logical_not` calls, four retention operations, two
backwards and four gradient getters. It also retains eight complete-prefix
rollback controls, five original F32 AD-domain refusals, one malformed-retained
request and eight stale-capability refusals. Both public-source release orders
are exercised. The explicit new output budget is 256 MiB, with 640 MiB startup
space and a 384 MiB running reserve; original child memory limits are unchanged.

## Actual reference and retained first failure

The fresh pinned Torch process completed all 240 cases and 1,200 logical calls
successfully, with exit zero and both output streams at EOF. Its stderr contains
one complete 554-byte gradient-layout performance warning for the first dense
view case, whose singleton axis has stride zero. The unchanged strict reference
supervisor requires empty stderr, so that first supervisory attempt exited one.
Its original failure, warning, process streams and complete observations remain
preserved. No warning filter or suppression was applied.

The separately named [v2 admission](../unified_retained_layout_population_v2/README.md)
binds every byte of that observed warning to the actual parameter and gradient
geometry and the exact installed Torch source files. It keeps the original
supervisory failure intact. Actual common2699 native execution and complete
physical replay using that explicit admission passed all 240 cases. This v1
package and its strict reference supervisor were not edited to obtain that pass.
