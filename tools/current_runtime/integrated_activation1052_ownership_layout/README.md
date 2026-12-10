# Native ownership and gradient layout successor

**Status: complete source ancestry sealed; native qualification is pending.**

The sealed HIA source is `01c20e8721ed19e1d27f04533df1187d2834b3326a4572aaddaed8c92e3ac566`
with 1,056 complete functions. Its direct parent is the 1,052-function ownership
candidate `4e90277f79d542603318eaf54e72b8604b60ff724763d9c5388b4d268657ac8b`.
The actual source-seal process exited 0 with both streams complete and no stderr.
The complete inverse chain recovered original800 source
`aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.

The parent ownership candidate was actually executed against all 244 frozen
diagnostic cases. It still failed the same 22 root Version observations and
48 retained-gradient stride observations. Releasing the consumed incoming
value alone was insufficient. Neither the parent's cold-build result nor
independent single-operation qualifications qualify this successor.

## Native changes

Four parent bodies change, and four complete functions are added. Every
other parent body and the original function order are byte-identical.

* `incoming_can_accumulate` retains the original owned-kind, unique source
  holder, dense-layout, live Storage and exact physical-refcount checks.
  For an incoming value whose distinct source has already been consumed
  (`source+448 == 0`), it also counts matching internal cache holds actually
  present at source fields 256/536 and 552/560. Same-source caches are not
  counted twice. External aliases remain extra physical references and still
  prevent accumulation. The actual Version increment implementation is unchanged.
* Same-shape F32 multiplication describes the gradient contribution using the
  incoming gradient first and the opposite raw tensor operand second.
  The complete existing two-operand layout body is retained with an explicit
  operand argument. Disabled gradient edges do not erase a needed multiplier.
  Broadcast/reduction and other dtype routes retain their previous implementation.
* A fresh gradient sum selects its layout from the old and new incoming
  layouts before rebinding. It clears alias fields and constructor Version mode,
  then uses the existing constructor to physically reorder into the preallocated
  preserve Storage. The internal logical workspace at field 160 stays contiguous.
* Native preflight counts all enabled parent edges, including duplicate edges
  and dynamic cat edges. Multiple contributions and same-shape F32 Mul targets
  reserve the existing alternate buffer before execution. Empty targets are
  skipped. Temporary first-visit marks are cleared on both success and failure;
  helper errors and their error codes are preserved.

The source projector verifies every declared complete splice, all helper
bodies, the full inverse to the sealed parent, and the entire original800 chain.
The two-cold driver preserves its complete parent implementation except three
identity labels. All 56 original source corruptions are retained; 21 additional
corruptions target the new routes, preflight, cache accounting and alias fields.
Those production gates are running in the separate cold-build process.

## Evidence boundaries

`evidence/source-seal-v1/` records the successful full ancestry seal.
The independent source review includes 115 interpreted refcount states and
24 preflight states; these are source/model checks, not native execution.

The first preseal invocation rejected a helper file because the inherited
parser requires an aggregate envelope. It exited before writing a source
contract or compiling. The original projector and complete failure records
are preserved under `evidence/preseal-parser-v1/`; the corrected projector
adds that envelope while preserving every native helper byte.

The candidate must pass two independent cold builds, the unchanged full
1,092-case mixed gate, additional real memory-exhaustion rollback/recovery,
and the original component and inherited qualification gates on this exact
source and executable. There is no full PyTorch rewrite or production promotion
claim in this source-only commit.
