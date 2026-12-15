# Original Tensor Saved, wire220: no-AD root domain

This independent candidate extends the frozen 2090 source. It preserves the
entire thirteen-function wire219 implementation, its detached unpack contract,
and all existing numerical and autograd function bodies. It does not implement
SavedVariable nonleaf-output reconstruction, gradient accumulator restoration,
forward gradients, hooks, inference tensors, or differentiable views.

## Protocol and representation

Wire220 uses version1 and the same eight-word request shape as219. Actions are
1=create, 2=Version check, 3=unpack original, and 4=release. Four trailing words
must be zero. A distinct 192-byte private Hold has magic3544388098518373448;
the whole frozen parent contains no occurrence of that magic. Its only literal
220 is an unrelated AMD lookup threshold, not command dispatch.

The admitted input is an existing CPU no-AD, no-history, non-view root with one
of the six public dtypes0/1/2/4/5/6, rank0..64, at most262144 logical elements,
and the inherited1GiB Storage/offset bounds. All previous geometry rules remain.
The original Tensor descriptor and UID are retained. No copy of values or
geometry is produced, and unpack does not call the new-descriptor publisher.

The Saved row borrows its Storage and Version handles through that retained
Tensor. A Saved record owns exactly one descriptor-private reference at312 and
one node reference at208. The original Tensor row therefore remains live after
the last public handle is released. A fresh public token is created only when
that original descriptor has no public handles; with an existing handle, the
public count is incremented and the same token is returned. This models original
TensorImpl identity, not a promise of a permanently live Python wrapper.

## Audits and release

The new format stores the original node, UID, Saved token, captured Version,
Storage, live Version handle, dtype and rank, with all reserved words zero.
Structural validation deliberately does not demand current Version equality.
After in-place mutation, check/unpack retain status6 from the old Version check,
while release can still free the stale Saved record.

Every new Saved is independently counted by its real role5 slot generation.
The root's312 count must equal that census;208 must equal312 plus existing
view-root retention600. The original graph audit remains unchanged. The
optimizer/private-reference audit adds the exact Saved occurrences to336 before
its unchanged equality check against312 and its unchanged scratch cleanup.
Only these witnessed borrowed Saved rows skip direct Storage/Version reference
increments in the Owner audit. The actual Tensor row still counts both.

All legacy geometry validators are retained as whole delegated bodies. Their
only fallback is a positively retained, fully validated new no-AD root. A copied
geometry validator omits only the old blanket private-ref-zero predicate; the
new exact Saved census supplies the stronger ownership condition. Existing AD,
view, numerical, public-count and transaction rollback functions are unchanged.

Generic Saved release cannot call graph collection because graph collection
already calls Saved release. An initial local text draft had that prospective
cycle; it was preserved as draft-before-acyclic-release.js and never compiled or
executed. Final release removes the private reference, Saved row and Hold first;
the public wire220 command then invokes existing graph collection. Old public
Saved access46..56 still uses its original128-byte format gate. Original219
also rejects220 handles by its own distinct magic. No legacy format is relabeled.

## Reproduction and phase identities

Run compose.js with the exact frozen2090 aggregate and a fresh output directory.
It generates the complete aggregate, whole-function inverse and source report.
It checks all2083 unchanged old bodies, protected219/217/218 bodies, exact wire
and magic occurrences, and all selected SSA edges/calls with the original16
parameter cap. The inverse restores the complete old aggregate and old order.

The actual local Python parser/partition has accepted2115 functions and39 new
units. Formal parser records and process SDK are separate immutable evidence;
source-report.json intentionally retains null phase fields from its earlier
generation. Future own cold must build all39 objects plus its link and bind123
complete artifacts, with unknown ELF until actual bytes exist. The source,
source evidence, cold evidence and native evidence are separate stages, avoiding
any source hash depending on its own later evidence.

## Necessary bounded native validation

The initial independent lifecycle driver will cover all six dtypes at scalar
and extended-rank roots, plus empty and rank64 geometry. It must read every
descriptor word and all eight Owner tables, with exact312/208 counts, borrowed
Saved references, Storage/Version/geometry liveness, same node/UID on unpack,
multiple Saved holders and multiple public references. It must exercise both
release orders and Saved-only survival followed by republishing, and end with
all owned resources released.

Rejections include foreign/null/stale handles, malformed version/action/tails,
AD roots and view inputs, mutated Version check/unpack with stale-release
success, and late rejected requests with byte-identical whole Owner rollback.
Coexistence tests retain old219 and legacy Saved positive controls. Observed
results, original request/response frames and full Owner bytes remain separate
from this planned scope. No new native or original-identity Oracle success is
claimed by this source package; the original detached219 official36 run remains
an independent unchanged run.
