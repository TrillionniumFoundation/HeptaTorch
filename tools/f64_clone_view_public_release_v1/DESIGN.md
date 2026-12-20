# Public clone release with live views

## Intended public behavior

The existing Tensor Objects protocol defines opcode 41 as release of a public
Tensor. Its release paragraph says that the public handle becomes unusable
immediately, while graph obligations may retain a private row or saved data.
Release is explicitly non-idempotent. Status 9 denotes an internal
object/extent obligation inconsistency; it is not the documented response to
an otherwise valid user release with retained graph references.

The complete protocol was fetched at repository commit
`fe4ee7484d10fda41249d2d53c3a853b72560a73`, path
`tools/tensor_objects/PROTOCOL.md`, Git blob
`9a12d7e2c447938fe3ee1f2de863b7590b058a69`. Its exact 14,936 bytes and complete
fetch response are in `evidence/PROTOCOL.md` and
`evidence/protocol-fetch-sdk.json`. This increment changes no Python binding.

## Why status 9 occurred

An F64 tracked clone can be retained both as an autograd parent and as the
storage root of a view. A view therefore can account for two different
internal obligations to the same clone. The existing `to_view_root_retain`
increments the common node retain count and the view-root hold count; the
autograd edge has its own common retain.

| Node field offset | Relevant meaning |
| --- | --- |
| 200 | Public ownership flag |
| 208 | Common internal retain count |
| 600 | View-root hold count |
| 320 | Root generation |
| 640 / 648 | Child's root node / root-generation snapshot |
| 408 / 664 | Child view / derived-view flags |
| 304 / 240 | Live node / live tensor row |
| 424 / 432 | Collection queue link / membership |
| 312 / 88 / 400 | Other gradient, leaf-edge, and saved obligations used by collection |

`typedclone2711_previous_tensor_row_release` first validates the complete
F64 node through `f64ad_node_valid` (or its existing F64 leaf-view route).
Its `incoming` block then invokes `stridedchain2414_incoming_valid`. That
older helper compares incoming autograd edges against the common count at
208. It does not subtract the separately held view-root references at 600.
Consequently, an ordinary private clone with a surviving view reaches the
existing `bad` block and `terror(..., 9)` even though its two obligations are
both legitimate.

The complete F64 clone validator already inspects its live root children,
their generation/version and layout state, and the exact view-root hold
count. The change preserves that validation and does not treat a failed
incoming check as sufficient permission to release anything.

## Reference accounting change

Only the failed incoming-check edge is extended. A new inline scan applies
only to a private clone with no separate leaf-edge obligation and a positive
view-root count. It checks that holds do not exceed common references, that
the common count fits its existing 32-bit bound, and that the node table end
does not exceed 65,536 slots.

The scan independently counts live children that name this storage root and
all autograd-parent edges that name the clone. Root children must still have
the matching generation, the view flag, and the derived-view flag. The scan
requires the exact equalities

```
observed view-root children == view-root hold count
observed autograd edges == common retain count - view-root hold count
```

Every intermediate count is bounded by its expected total. Mismatches take
the existing status-9 branch. The scan does not write reference counters,
release storage, free a node, or restore a public handle. A successful result
leaves the private row retained for its surviving references.

No helper function or imported signature is added: unit 04 already uses all
256 allowed signatures. The full-source inverse is the exact published d666
source; the other 30 compilation units remain byte-for-byte identical.

## Collection order change

The first reference-count-only candidate exposed a second ordering issue.
During the initial descending collection pass, a private zero-reference view
can be queued before its older clone root is visited. The view is still live
at that instant, but its queue fields are set. The existing complete F64 view
validators require those fields to be clear, so validating the clone's
remaining children before draining the queue rejects that transient state.

`graph_collect_since` now defers this optional row validation only for a
tracked F64 clone with positive view-root holds while the collection queue
is nonempty. The original collection floor is carried through the existing
queue blocks. The existing queue iteration bound and rejection branches are
preserved.

After the queue is empty and the session status is healthy, a bounded pass
from `max(collection_floor, 1)` to the node-table end revisits live, private,
tracked F64 clones with positive common and view-root references and no
gradient-binding, leaf-edge, or saved obligations. It calls the same
`tensor_row_release` complete validation and requires both a success result
and a healthy status. It does not weaken either F64 view validator. A root
whose last reference disappeared is reclaimed by the existing queue logic;
the existing root-hold guard in `graph_node_release` is unchanged.

## Evidence scope

The immutable 34-case test uses ordinary public API calls, independent
identity/permutation gradient expectations, exact F64 values, and complete
request/response frame checks. It covers tracked/untracked leaves and clones,
one to three clone parents, multiple views, both release orders, backward
before and after release, repeat backward, scalar and empty shapes, maximum
256-element payloads, F32 controls, explicit session close and repeated close.
It audits live obligations after public releases and checks that each released
Python handle is unavailable while surviving views retain their values,
layout, alias identity and backward behavior.

The exact same 34-case bytes are used for basis/candidate comparison. The
original focused20, flatten46 and shape68 tests are unchanged. They are
finite native functionality checks. They do not establish strict Torch
interoperability, source33, original35, owner/source proofs or full PyTorch
completion. The lifetime reference here is the documented HeptaTorch public
release contract; this test does not execute a Torch reference.

`RESET_RECOVERY.md` separately records the loss of the unpublished pre-reset
raw attempts. The first 32/34 observation and the interrupted second build
are not promoted into retained execution evidence. All fresh runs in this
persistent directory have their own new source bindings, complete process
streams and termination records. New controller setup failures are retained
with their original scripts and receipts as well.
