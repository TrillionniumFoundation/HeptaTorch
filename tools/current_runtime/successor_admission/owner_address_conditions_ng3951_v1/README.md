# NG3951 address primitives: exact equations and remaining premises

This source increment checks thirteen complete functions against their exact
8556 predecessors, then derives the actual unsigned SSA equations and every
byte read or write. It does not admit an arbitrary owner state. Full source33
and the descriptor-kind memory induction remain **HOLD**.

The source inputs are projected NG3951 `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`
and the predecessor `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2`.
The runner streams both whole files, checks their complete digests, and captures
each full function. Every captured old/new function is byte-identical. The
small interpreter rejects unknown operations, wrong scalar widths, signed or
floating operations, unknown callees, and undefined checked shifts. It retains
the 4096-instruction and 128-guard limits. Its `usize` width is explicitly 64.

## What the source equations establish

Let `H = 139264`, `T = 2**63`, `S = so_uget(state, 16)`, and
`D(S) = 552*S + 144`. Arithmetic in the unconditional source equations is
unsigned modulo `2**64` unless a checked operation is shown.

`so_uget(state, a)` reads precisely eight bytes at `H+a+i`, for `i=0..7`,
and assembles them little-endian. Thus `S` depends precisely on physical bytes
`[139280,139288)`. The read helper contains no write. `so_uput` writes precisely
eight bytes at those corresponding translated offsets. The two helpers are
fully derived, rather than assigned an unverified read-only or write summary.

The actual `object_address` has two exhaustive branches:

* For `a < T`, it returns `a` and reads no state.
* For `a >= T`, it returns `H + D(S) + (a & (T-1))`, with the actual modulo
  operations retained. Its sole state input is the eight-byte word defining S.

`getw` and `putw` call `object_address` once, then read or write exactly eight
successive physical bytes in little-endian order. `put4` writes exactly four.
`memory_fill` translates its address once and uses the supplied length.
`so_fill_range` and `so_copy_range` use the fixed H prefix. All actual primitive
argument positions, including the copy destination and source, are checked.

`dptr(state,n)` is exactly the page-pointer word read at
`4096 + 8*(n >> 8)`, plus `672*(n & 255)`. Under the original lookup premise
`1 <= n <= 65535`, the page-word read occupies `[4096,6144)` and is untagged.
The source equation alone does not establish that the page pointer is allocated,
tagged, aligned, live, or disjoint from another object.

## Capacity and affine translation

A nonzero **so_state_size** result requires all of the following actual guards:
`4 <= S <= 65536`, S is a power of two, `16 <= P <= 2**30`, and P is a multiple
of sixteen. Under those guards the returned size is exactly `D(S)+P`.
The maximum physical owner size is therefore

`139264 + 552*65536 + 144 + 1073741824 = 1110057104 < 2**31`.

An invalid capacity returns zero from `so_state_size`, but `object_size` still
adds H and returns 139264. Nonzero `object_size` is consequently insufficient
to establish capacity admission.

For a tagged logical extent `T+q` of length L, additionally require
`0 <= q`, `0 <= L`, and `q+L <= P`. Since P is at most `2**30`, every address
inside that extent stays on the tagged side of T without a u64 wrap. For
`0 <= k < L`, masking `T+q+k` removes only T, and the physical address is
exactly `H+D(S)+q+k`. Its upper bound is below the admitted owner size, hence
also below both `2**31` and `2**64`. This is the explicit integer argument
that permits affine byte-interval reasoning; the raw modulo formula alone
does not permit it.

## Conditions that the complete owner theorem must still discharge

S must remain stable between a lookup and a later write. Every intervening
physical write must avoid `[139280,139288)`, or prove the same entire eight-byte
postword. A fixed-header `putw` with its complete byte interval below H avoids
S; that fact does not cover arbitrary `so_uput` or bulk writes. A zero slot
lookup followed by a write at offset sixteen can hit S directly.

Distinct allocated descriptor and data extents must be shown disjoint in the
same current owner. A complete 672-byte descriptor extent and an offset in
`[0,672)` are necessary before its relative fields can be compared. A write
preserves the kind word only when its entire physical interval is disjoint
from descriptor bytes `[40,48)`, or separately establishes a valid complete
eight-byte kind postword. A partial zero fill does not establish that postword.

A clone or resize can change S and the physical data base. These local
fixed-S equations do not prove that the clone relocates each old extent
correctly, nor do they transfer physical qualification between owners.

Six semantic controls alter the data-base multiplier, slots-word address,
word byte count, descriptor stride, byte assembly shifts, and final put4 byte.
All must fail the derived equations themselves; a whole-source digest mismatch
is not counted as a semantic-control result.
