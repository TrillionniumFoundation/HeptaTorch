# Page allocation and complete caller range

The proof is tied to all 31 compiled units of NG3951, the complete projected
source and the complete aggregate. Every projected definition must equal its
compiled definition. Whole SSA typing covers each selected body before
projection or control-flow analysis.

## Caller domain

All four actual calls of descriptor_page are enumerated from the complete linked
call graph. An exact SSA identity-flow fixed point follows the captured next-node
word through block parameters. Values computed by instructions retain separate
identities. Each call must be dominated by the false edge of a u64 comparison
against 65536, using the same captured value. The CFG splits edges explicitly:
mere dominance of the false successor block would not suffice if another edge
could bypass the comparison. Loops are included without unrolling or rank
sampling. The original mutable owner is derived from the function signature;
the F64 empty-descriptor function has a read buffer before its mutable owner.

## Capacity and failure frame

storage_capacity reads the current owner geometry. Its only possible writes
are the fixed requested-capacity words at offsets 48 and 56 and the sticky
error word at 0. All helper closures are checked over their complete source
and must be strictly read only. Entry and growth-loop segments cover every
source block. The backedge performs no memory operation and doubles only a
candidate request. Every success preserves all owner bytes. Every failure
either preserves a pre-existing nonzero status or calls terror with 3.

Under 16 <= P <= 2^30 and the source guard delta <= 2^30-P, the growth target
P+delta is nonwrapping. A continuing candidate is below the target, so doubling
is below 2^31. Starting from P, at most 26 doublings suffice. A requested capacity
can exceed 2^30 when the current P is not a power of two; this theorem does not
misidentify a request as an already admitted new owner. The outer resize and
retry procedure is a separate composition obligation.

## Allocation and publication

The exact five allocation return paths are retained. Positive success performs
both capacity checks, reserves the extent and both distinct slot families,
writes all seven exact metadata words and the hold header, then clears exactly
the requested payload before returning its tagged pointer. A zero return
follows either a failed capacity check with a nonzero error or terror(9).
Sticky-error source paths guarantee that positive requested status remains
nonzero.

descriptor_page allocates exactly 172032 bytes for 256 descriptors. Its
post-allocation error check prevents publication on every allocator failure.
Successful publication writes the exact pointer and hold handle into the two
page tables. The existing-page branch is read only.

For 0 <= node < 65536, the page index and in-page index are both at most 255.
The pointer table occupies [4096,6144), and the ownership table [6144,8192).
Every full 672-byte descriptor and its kind interval [40,48) lies within the
172032-byte page. The proof checks the complete 65536-node domain and retains
all 256 descriptor interval rows.

For a valid allocation q with q+172032 <= P <= 2^30, TAG+q and every page offset
stay below 2^64 and in the tagged half. Exact object_address source resolves
them to 139264+144+552*S+q+offset. The zero-fill contract therefore covers every
new kind word before page publication.

## Open composition

Extent freshness requires the live/free disjointness invariant and cannot be
deduced from a nonzero address or an in-bounds interval. Slot allocation and
lookup require the published row/generation contracts. Outer owner creation,
migration, retry and rollback, and dynamic-array layout remain explicit
obligations. This local source theorem does not execute native code, change
the original GuardVM or its budgets, admit Source33, or promote the default.

