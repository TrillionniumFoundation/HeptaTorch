# Typed multilevel view backward, opcode 221

This native HIA extension starts from the complete fixed 2043-function source
`d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b`.
Its initial 2,067-function composition is
`9cf77ddb76d73679d8cfe2c43897425cce6c28a810b8f56702242af97db4a137`.
Source composition and SSA checks have actually completed. This source-stage
commit does not claim native execution or numerical/lifetime qualification.

## Native scope

Half and BFloat16, ranks 5–64, nonempty contiguous positive-stride nested view
intervals, one through 64 real op44 edges, and `retain_graph=True`. The leaf has
zero storage offset, exact two-byte-per-element Storage, and at most 262,144
elements. An explicit noAD seed has the root's complete dtype and shape, separate
Storage and Version, and finite logical values. Repeated leaf accumulation keeps
the existing 220 conversion, rounding and finite-overflow-to-infinity semantics.

Each view has an actual immediate parent in descriptor field 48. ViewInfo 640
retains the same ultimate leaf independently. A graph-owned 64-byte Hold in the
existing 272 slot records a marker, schema version, self node/incarnation,
immediate parent node/incarnation, depth, and leaf node. The original graph
release path owns and releases this Hold. Every backward traverses each actual
parent, checks incarnation ordering and exact depth, and verifies shared
Storage/Version, each saved creation Version and every nested visible interval.
The contiguous injective domain allows the validated composition of these
inverse maps to scatter directly into the leaf's zero-initialized gradient.

An intermediate view with no public handle but a live graph edge retains its
private Tensor and geometry until that last graph edge releases it. This is
explicit internal ownership; it does not claim that PyTorch retains the Python
Tensor wrapper. Public lookup still rejects released wrappers. The existing
leaf gradient binding and public gradient retain/release operations allow a
gradient to outlive leaf and graph release.

## Wire actions

All commands start `[221, 1, action, handle, word4, word5, 0, 0]`.

| Action | Operation | word4 | word5 |
| --- | --- | --- | --- |
| 1 | Backward from a view root through every parent | Seed handle | 1 |
| 2 | Publish a leaf's gradient, or return zero if absent | 0 | 0 |
| 3 | Clear a leaf's gradient binding | 0 | 0 |
| 4 | Query a published gradient | 0 | 0 |
| 5 | Read its complete logical raw16 values | 0 | 0 |
| 6 | Release a published gradient | 0 | 0 |
| 7 | Create an op44 view of a leaf or existing 221 view | Geometry payload offset | Payload bytes |
| 8 | Query a leaf or 221 view | 0 | 0 |
| 9 | Read its complete logical raw16 values | 0 | 0 |
| 10 | Release a leaf or 221 view public handle | 0 | 0 |

Action 7 uses the existing complete rankN geometry wire representation and
bounds checker. Existing input/leaf constructors remain available. Transaction
failure continues through the original whole-Owner rollback mechanism.

## Composition custody

The composer adds 24 functions and replaces three shared entry bodies:
descriptor admission, Tensor-row release and command dispatch. Each original
shared body is retained verbatim under an explicit alias. Every other 2043
function body is unchanged. The composer reconstructs the entire original
source byte for byte and checks complete inverses for all derived layout,
alias, VJP, backward, release and response functions. The metadata and incoming
references excluded from the original zero-field layout are checked by the
new bounded parent traversal.

Low ranks 0–4, noncontiguous or overlapping view intervals, empty tensors,
nonfinite seeds, other operators and retain_graph=False require later scopes.
The separate twelve-case Torch design observation is not an installation-custody
reference or this implementation's runtime qualification.
