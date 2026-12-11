# Incoming preserve-cache replacement - source layer

This layer has 1,179 functions. Its parent is the complete final1177 source
9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36.

Only the existing incoming_construct call to dview_trim_preserve is routed through
a new preparation helper. Two helpers are added. Every other 1,176 original
function body is byte-identical, including dview_trim_preserve, incoming_bind,
incoming_drop_value, incoming_drop_cache, alloc, storage_capacity, hold_release,
and so_version_release. The complete original source is recovered byte-for-byte
by removing the two exact helper bodies and reversing the single call change.

## Actual problem and repair

The original input4 distinct-sibling-view graph reaches a retained noncontiguous
middle view through two incoming edges. The first contribution can still own the
same storage as that node's preserve cache when a fresh sum needs another
noncontiguous buffer. The original trim function correctly refuses to mutate
shared storage. Its exclusive-reference and version checks remain unchanged.

If the current incoming storage equals the existing preserve-cache storage,
the new preparation helper validates the old hold, owned storage, version,
extent and data pointer. It allocates a separate complete replacement before
publishing any new cache field. It preflights a Version slot before calling the
original allocator. Allocation refusal keeps the old incoming/cache references
and data intact. Only the existing error and growth-request scratch words may
change.

After allocation succeeds, the helper installs the new cache, releases the old
cache hold, then releases its Version reference. The old incoming references
remain live until the unchanged incoming_bind retains the new pair and drops
the old incoming value. The original drop-value and drop-cache paths subsequently
release both replacement references. Old Version counters are not reset or
patched; the new independently allocated Version starts at zero.

Unoccupied caches and distinct incoming storage use the complete original trim
function. Arithmetic kernels, axis order, public gradient metadata, graph history,
SavedTensor rules, error encoding, and the default800 entry are unchanged.

## Existing source-model evidence

The original failed request was first reproduced through the complete original
HIA entry with an identical response and all 699,024 captured Owner bytes. The
candidate then completed the same request with partial result [0,5,1,0].
The actual HIA so_audit returned 0. The original wire53 wrapper returned outer
status0 and successful record value1; these are different protocol fields.

The source model also exercised five allocation-preflight refusals and ten
reference/extent invariant refusals. The capacity cases include three explicitly
synthetic slot-table saturation fixtures. They execute the existing HIA slot and
capacity functions; they are not native OS allocation-failure results. Successful
replacement, old-reference release, unchanged incoming_bind, and final original
cleanup were interpreted and checked.

Original failing drafts and the parser-only separator failure are retained in
their independent evidence directories. No original fixture or numeric predicate
was changed.

## Qualification boundary

The project reconstructs the full frozen parent and requires its complete
original800 inverse. The inherited fixed generic parser, global SSA and support
ABI checks, 16-parameter bound, physical partitioner, and per-unit fixed858 native
compiler constraints remain intact. Their three complete framework files have
explicit whole-byte inverses.

Local source controls cover 31 complete corrupted-source roles, two production
refusals per role, and five corrupted contracts. Source controls are not numeric
qualification. The formal source pipeline separately records the complete source
seal and every physical compiler result. Parent source-control results are not
implicitly transferred as a new execution.

This layer has no cold-build or native numerical qualification claim. Runtime
admission, the original input4 graph, broader retained-gradient tests, repeated
backward, allocation rollback, and complete numerical readback must run against
the eventual new native image. No previous image's PASS transfers to this source.
