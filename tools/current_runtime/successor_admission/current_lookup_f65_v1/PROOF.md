# Current NONSCAN lookup: exact f65 source component

This package proves a **conditional source component** for the complete
11,923,768-byte source
f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903
(3,752 functions). It does not qualify source33, original35, a native image,
the default runtime, or the entire rewrite.

## Why the old proof cannot be used directly

The current public_node first calls rankn_previous_public_node. If the result
is nonzero it executes scanad3845_selected. For a NONSCAN result it calls
scanad3845_previous_public_node, which calls the same old alias again before
checking rank. The old checker requires exactly one alias call.

The original API remains byte-for-byte frozen with its 8556 / 3,632 and
canonical800 identities. Actual execution records both original refusals:
the original API rejects f65's identity, and the old single-alias checker
rejects the current wrapper's unadmitted scan selector.

The current previous wrapper can be projected by changing only its complete
function declaration from scanad3845_previous_public_node to public_node.
That projection is checked in both directions against the entire previous8556
public_node. The unchanged old checker is run separately on that explicitly
derived analysis subject. The actual current public_node is never replaced
and is proved independently.

## Exact theorem

Assume capacity is 65,536, the original owner and offset invariants admit all
executed reads, and the memory has no concurrent external writer. Assume a
queried original-recipe descriptor, including any same-frame temporary, has
kind outside {63320,63321}.

* If the first alias returns zero normally, current public_node returns zero
  immediately. There is no selector, second lookup, additional state read, or
  new error write. Any effects of the inherited alias are retained exactly.
* A normal nonzero alias result cannot follow a direct terror tail: every such
  tail immediately returns terror's zero. It also cannot follow a resolver
  error: resolve_handle's error returns zero; the actual so_tensor_live(state,0)
  reaches zero before any owner-table read; the alias then returns terror's zero.
* Every remaining transitive dependency of a successful alias is read-only.
  The checker visits all 15 complete actual bodies and all static callees.
  Pure scalar operations and buffer loads are deterministic on a fixed state;
  normal returning repetitions therefore return the same node. The selector
  is also read-only. The second alias gets the identical state and handle.
* Rank [0,4] returns that node without writes. Rank [5,2^64-1] returns zero and
  writes error 7 to the initially clean error word. The rank partition is
  complete and disjoint, not a set of sampled ranks.
* A separate complete actual path for an arbitrary initial error in
  [1,2^64-1] returns zero after only getw(state,0). Its contrapositive justifies
  the clean-error premise for any normal nonzero alias result.

For equivalence to canonical800 the original public flag domain is {0,1};
the complete original lookup proof verifies the public-count predicate and
whole alias inverse on that domain. This component does not silently extend
that historical flag domain.

## Selector domain

The actual selector is evaluated in the unchanged GuardVM over the Cartesian
product of four full-u64 node regions and four full-u64 kind regions:

| Variable | Complete, disjoint intervals |
|---|---|
| node | [0,0], [1,65535], [65536,65536], [65537,2^64-1] |
| kind | [0,63319], [63320,63320], [63321,63321], [63322,2^64-1] |

All 16 cells are checked. The selector returns one exactly for an admitted
node and either scan kind. Invalid nodes read capacity only. This proves the
selector decision; it does not prove the SCAN chain or original recipe
population excludes the scan kinds.

## Error-byte frame

The original getw and putw loops at logical offset zero are interpreted in
full by a separate small evaluator. The frozen GuardVM is not edited.
object_address(state,0) is executed by the original GuardVM and returns zero
without owner reads.

For getw, eight independent symbolic bytes, each ranging over [0,255], are
carried as exact nonoverlapping bit terms. All eight actual iterations produce
sum(byte[i] * 2^(8*i)), with exactly physical reads 0 through 7 and no stores.

For putw(error=1) and putw(error=7), all eight actual iterations store exactly
the little-endian code to physical bytes 0 through 7, then return the code.
The actual terror body is checked for clean and arbitrary nonzero initial
error words. It returns zero, writes the code only when the old error is zero,
and otherwise preserves the full old error word.

These normal-return claims require a valid state byte interval [0,8).
A failing load/store is not claimed to roll back. The only possible completed
store prefixes are the explicitly recorded prefixes of bytes 0 through 7.

## Fail-closed controls and complete sources

Twenty-six main negative controls cover selector boundaries/kinds/polarity,
wrong fields, an inserted mutation, bypassed rank checking, rank-four and
rank-five boundary errors, wrong error code/offset, incomplete and overlapping
byte loops, nonzero error returns, sticky-error overwrite, nonterminal error
tails, duplicate resolution, and a missing transitive owner dependency.
A separate twenty-seventh control reverses the actual initial error-prefix
guard. Every control is rejected; complete mutated bodies are preserved.

The complete old API package and its 70 locked members are included.
Its reversible GuardVM derivation, branch assertions, 4,096-step bound and
128-call depth remain unchanged. The component uses explicit readers only
after the whole read-only closure argument. It does not label mutation
primitives as readers.

## Source and qualification boundaries

The complete source is materialized from frozen fe23 by one whole
f64clonejoin_previous_backward replacement. The 9,901-byte before body and
9,903-byte after body, complete forward and inverse, all source bytes,
old source8556 and canonical800 are included. That unrelated retained-gradient
change is not itself requalified by this lookup component.

All first-run inputs are re-read in full and their bytes, modes and physical
identities must remain equal. A portable recovery creates new physical
identities and re-runs the complete main proof and prefix supplement. Entire
proof and control output bytes must match the original outputs; input ledgers
and elapsed times are newly measured, never copied as new qualification.

The original preflight treats a stage's normal return as PASS. **Do not wire
this component's conditional dictionary into that callback.** Such integration
must first discharge every remaining population, owner/layout, phase and
provenance obligation, or reject. This package changes no old API, stage
callback, default, or native runtime. No native or Torch process is run here.
