# Explicit grad_fn observation on owned-view1177

This independent source layer changes only `inspect_command` on the sealed
`integrated_activation1177_owned_view` parent. The candidate contains 1,177
functions; the other 1,176 complete function bodies and their order are unchanged.
The parent already includes the PReLU layout and owned-view ownership repairs.
This layer does not include the separate graph81 Saved accessor repair.

## Why the observation needs two modes

The completed original35 run on the earlier1173 image executed all35 suites:
34 passed and original76 failed. Original76 actually executed all76 cases:
61 passed and15 view-history observations failed. Its fixed Torch observers
explicitly read `grad_fn`, including a second getter pass for current graph
edges. Those reads may refresh a stale view's history.

The preserved original mixed case804 establishes the other behavior. A plain
metadata read retains the old retained-gradient target; explicitly reading
`grad_fn` refreshes history and changes that target. Changing every opcode13
read to refresh would reintroduce that real regression. The earlier unconditional
getter candidate and its source-model results remain historical evidence, not a
candidate promoted by this layer.

## Wire semantics

The existing eight-word command remains unchanged. Opcode13 uses word1 for the
public Tensor handle and word2 for the observation mode.

| Mode | Operation | Owner effects |
| --- | --- | --- |
| 0 | Ordinary metadata read | Complete Owner bytes stay unchanged on a valid read |
| 1 | Explicit grad_fn getter, then ordinary metadata encoding | Calls the original real view-history refresh and capture/rebind code |
| 2 through UINT64_MAX | Invalid mode | Original error status4 after valid-handle admission |

All other inspect opcodes retain their original dispatch and encoder. The
opcode13 response remains the original encoder and format. The new layer does
not synthesize graph labels, alter gradient words or increment Version fields.
Mode1 uses the actual ultimate-base edge, preserves captured old Saved identities
and is idempotent when the history epoch already matches Version.

The original handle resolution and public-node checks run before mode admission.
A prior sticky error has priority; an invalid or released handle still reports
its original handle error before an invalid mode. Valid prefix handles use the
unchanged `resolve_handle` logic. The original `terror`, transaction rollback,
history capture, release and response encoding bodies remain complete and
unchanged.

## Mapping the existing original76 observers

`observer_adapter.py` has exact complete-file pins for five original readers.
It changes the two explicit getter calls in each view14 reader and the one
explicit getter call in the scalar32 override from `one(13, token)` to
`one(13, token, 1)`. The view26 and input4 readers use the updated support reader.
Only their complete support-source identity is rebound.

Every changed call is inside the original `snapshot` function that records and
compares `grad_fn`. The adapter preserves every expectation, numerical comparison,
case, call order and denominator (view26/scalar32/view14/input4 =26/32/14/4).
Every complete generated file has an exact inverse back to its original bytes.
The old mixed case804 observer and all metadata-only calls remain unchanged.

`apply` runs after the unchanged legacy source admission. It creates an isolated
copy of the complete original frozen payload, with a separately recorded actual
reader/support manifest and original manifest retained. The old
`source-bindings.json` describes the original admitted input; the new
`explicit-gradfn-source-bindings.json` describes the executed derived files.
No old directory is overwritten.

## Argument-domain audit

The saved source census examined3,297 complete Python sources and1,028 literal or
call matches. Twenty-four nonzero/dynamic matches were independently classified:
23 were opcode-membership or report-count data, and one used the separate
HTOSOBJ1 storage protocol. One pre-existing malformed historical Python file is
explicitly listed rather than counted as parsed.

All76 complete physical original76 request streams were decoded:82,507 packets,
including14,070 opcode13 commands. Every one used word2=0; there were no
unparsed physical files. The original opcode13 encoder ignored word2; its uses
of that argument belonged to the separate39/40 inspect operations.

This is a bounded source and physical-stream census. It is not a proof about
arbitrary external dynamically generated requests. The complete audit is in
`mode-census.json`.

## Source verification and limits

The production source gate verifies the complete owned1177 parent, exact one-body
replacement, complete inverse, original parser limit of16 block parameters,
global SSA and public-node/getter ABI equivalence. Its complete recursive
`verify_source` binds physical inputs before and after execution and returns the
original800 source bytes and proof.

The semantic model executes the actual integer HIA interpreter over the complete
captured physical Owners from all15 original native failures. It checks real
history capture/rebinding, unchanged complete Version tables, unchanged user
Storage payloads, original Saved roles, mode0 immutability, idempotence and19
additional route/error controls. A second model reads all56 original case804
request frames and all16 metadata Owners, preserves every byte under mode0 and
compares mode1's topology/retained-target routing with the captured actual refresh.

These are source models. Memory primitives are explicit boundaries; the graph
collector, response encoder and allocator growth are not executed. The model
does not claim a complete native poststate or native whole-packet rollback.
The source controls retain all22 complete corrupted candidates and require two
production refusals each, plus actual semantic/ABI checks where specified.
Observer controls also reject changed originals, modes, comparisons and proofs,
and exercise the complete isolated `apply` path.

The preflight does not compile or run a native image. Original76, original case804,
invalid-mode atomic rollback and all final integration gates require fresh
execution on the final combined image. No earlier source model, cold build or
native qualification is transferred. The whole PyTorch rewrite remains open.
