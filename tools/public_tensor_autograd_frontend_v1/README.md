# Ordinary native Tensor autograd candidate

This independent namespace extends the first public Tensor package with
requires_grad, sum(), backward(), grad, gradient clearing, mul(), operator *, relu(),
matmul(), operator @, and retain_grad(). The package sends
the existing public HIA commands to the same persistent native process. It does
not implement gradients, reductions, numerical kernels, or a Tape in Python.

## Source and execution scope

The only admitted runtime is the source-owned main3777 profile:
12194906 source bytes, SHA256
038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42;
13737984 image bytes, SHA256
8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd.
The original 26483-byte Owner, SHA256
09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19,
keeps its 21 imports and four-argument step signature. Every new execution must
pass the complete current source, two cold builds, native product readback, and
original process/custody gates. Historical image success does not qualify this
new public entry.

The finite domain is CPU float32, ranks zero through four, ordinary public1
creation, addition, multiplication, ReLU, all-element sum, tracked matrix multiplication,
and ordinary first-order backward.
requires_grad and retain_graph must be actual bool objects. An explicit seed
must be a live Tensor in the same Runtime; the original HIA code checks shape.
Implicit seeds use the original native scalar rule. Higher-order gradients,
arbitrary operators and other dtypes are outside this source-owned profile.
Matmul operands must come from this Runtime's public1 creation or a previous
tracked matmul result. Add, sum, mul, ReLU and gradient wrappers are not admitted
as matmul operands in this finite version. Shape and native dtype validation
remain inside the unchanged HIA command.

After actual qualification and installation, the ordinary API has this form:

    from heptatorch.tensors import Runtime

    with Runtime(qualified_build, dtype_runtime=qualified_dtype) as runtime:
        x = runtime.tensor([1.0, 2.0], requires_grad=True)
        middle = x + x
        loss = middle.sum()
        loss.backward()
        gradient = x.grad
        assert gradient.tolist() == [2.0, 2.0]
        x.grad = None
        assert gradient.tolist() == [2.0, 2.0]
        gradient.close()
        loss.close()
        middle.close()
        x.close()

These values are an example of the intended finite API, not a substitute for the
actual CI receipts. The explicit build and dtype roots are authenticated by the
unchanged source-owned runtime catalogue and full original dtype admission.

## Public commands and lifetimes

Creation sends public1 with the original boolean flag. Addition sends public2,
operation1. Multiplication sends public2, operation3; ReLU sends public3, operation5.
Sum sends public4, operation7. Metadata uses the complete 128-byte
public13 mode0 record; logical reads use public39. Public13 has no dtype word.
The dtype is justified only by the closed float32 construction and gradient
domain and the original native dtype namespace.

Backward sends public57 with the actual output, optional same-Owner seed, and
retain flag. Gradient access uses public91; clearing uses public92 with zero.
The ordinary low-rank getter publishes a canonical handle without another
acquire when it is already public. The wrapper reuses the one live Python
wrapper for that handle. Closed publications are drained before another getter,
so native generation changes remain visible. The selected matmul/DAG getter has
different acquire behavior. A tracked public32 result records that provenance.
Every selected getter returns one owned native reference. When its public handle
already has a live Python wrapper, the Runtime sends exactly one public41 to
balance that extra acquire, then returns the existing wrapper. A first publication
keeps its one reference. Canonical leaf getters never receive this balancing drop.
A failed balance poisons the Runtime and preserves the original exception; it
never retries an uncertain release or silently declares a successful gradient read.

A gradient wrapper independently owns its public native reference. Clearing its
leaf binding does not close a held gradient. Tensor wrappers strongly retain
their Runtime; the Runtime uses weak wrapper references and queues finalizer
drops until a safe native frame boundary. Graph/Tape and Storage ownership stay
inside HIA. Parent Python objects can be released while a gradient remains live.
The final public drop and original Owner close/EOF are both checked. Public
reference counts are never inferred from Python reference counts.

The API preserves the candidate Owner's existing error behavior. It does not
restore a saved Owner after failure. Three precisely scoped fixture refusals
require whole committed Owner byte equality: an implicit seed for a nonscalar,
a mismatched explicit seed shape, and an untracked scalar root. They are not a
claim that all ordinary backward failures are transactional; the existing
selected retained/Saved error commit path remains unchanged.

## Complete finite execution gate

The original eight Tensor numerical cases, native add refusal, chunk-boundary
read, host argument boundaries, and lifetime tests run on both cold images
through this new package. Their numerical case objects are unchanged. Because
requires_grad=True is newly supported, the prior unsupported-True host case is
explicitly replaced with rejection of requires_grad=1; this single fixture and
observer edit is retained with its complete inverse.

The complete fixture now has 32 trajectories and 408 source-owned actions. The
original 16 trajectories and all 153 original actions remain exact. It covers
ranks zero through four, an empty tensor, scalar and explicit seeds, shared
parents, repeated accumulation, clearing with an old held gradient, loss of an
intermediate public wrapper, canonical getter reuse and re-publication, and
the three original native backward refusals. Ten appended trajectories add
scalar and broadcast multiplication, shared operands and repeat accumulation,
untracked operands, rank-four and empty ReLU, explicit seeds, native retained
intermediates, composition, and an incompatible-shape multiplication refusal.
Each side retains the original six host-only rejections and adds four mul/relu
host rejections. The returned-gradient lifetime is unchanged. All 220 public captures per side
are recovered from the actual original request/response bytes.

Two further cases preserve all 26 prior trajectories and their exact actions.
The negative-weight composition checks gradient [+0, -0, 2, -1], including the
held gradient after binding clear and parent release. The negative-upstream
ReLU case checks [+0, +0, -4]. Optional `values_binary32_hex` records exact
little-endian expected bits so JSON regeneration cannot erase a zero sign.
Each of the four original value readers admits this field only when its
complete length matches and every changed word differs solely in zero sign.
Actual native/reference payloads and their byte-for-byte comparison are
unchanged. The fixed HIA and Torch source analysis predicts these results;
the appended native and Torch cases still require actual execution.

The pure reader accounts for every initialization frame, public request,
native result, full query record, logical payload, public generation, release,
and final EOF. It checks the three original complete Owner rollbacks, the additional shape-refusal
Owner rollback, and the entire
12-word allocator census. Tensor, Version, Saved and Scratch must be empty;
internal descriptor Storage/Hold pairs are not falsely assumed absent.
No accepted native frame is omitted from the semantic trace.

A separate real pinned Torch process executes the same 32 fixture trajectories
and 220 captures. It uses the complete original 2.15.0+cpu wheel and git pin,
AVX2 dispatch, one thread, original 300-second supervisor, all eleven original
provenance predicates, and complete before/after wheel custody. The unchanged
private installation is reused; its full source, wheel and pip reports are
copied to a fresh reference source root without filtering. The full same pip
report contains both requested Torch and NumPy rows and is bound to both
original report roles. No Torch import occurs in the production package.

The final reader joins the complete original baseline, both new native
trajectories, and this actual reference process. It compares shapes, numel,
requires_grad, float32 dtype, every logical binary32 value, and nonempty strides.
All additional original query and reference metadata is retained. Empty strides,
native generations, Owner counts, and Python reference counts are not equated.

## Derivations, failures, and qualification

The first public Tensor production files are unchanged. This namespace keeps
complete parent/current source images, every coordinate edit, and full forward
and inverse recovery. The original Session, wire protocol, runtime catalogue,
HIA functions, Owner, compiler, linker and numerical budgets are unchanged.

The dtype prerequisite uses the complete canonical-ELF representation repair
published at c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280. Its historical parent and
original failed run are retained. The new workflow checks out the dtype and
autograd sources at the same exact workflow commit, then verifies every full
declared file. It does not claim the historical parent contains repaired bytes.

The request journal is now composed explicitly with the complete journal V2
source published at 9b6224e9fe448fe688b19701ba008fab74f8db56. This is the same
autograd package, profile, native image and Owner. Its complete Runtime can be
derived in either order: journal plus autograd, or autograd plus journal. Both
whole-file inverses recover their exact published parent. The public Tensor
class and autograd methods remained exact in that journal-only composition.
The present matmul extension records the additional whole-method differences
and restores both complete journal/autograd parents with explicit inverses.

Each request appends its full original STARTED and terminal event to
request-events.jsonl. During an open session, runtime-state.json contains
constant-sized counters and the immutable admission proof is written once.
At termination the complete log is read back before the original runtime.json
and its entire complete_request_events array are produced. Both the baseline
and autograd pure readers independently reconstruct every event, verify the
prefix hash chain, compare all terminal fields, and read all four journal files
again with their complete physical identities. No request, native response,
Owner state, or refusal record is dropped.

The three inherited initialization/close cleanup calls retain the original
exception and attach cleanup failures as exception notes. The independently
published journal fixtures explicitly use a non-native Session; they do not
supply HIA execution evidence. Original Session rows are still retained by that
unchanged transport. This source composition addresses repeated journal writes,
and makes no constant-memory claim for the entire Runtime. The original 57
workflow steps, eight baseline cases, all sixteen original autograd trajectories,
reference process, numerical predicates and all original execution budgets are
retained. All appended trajectories run in those same original processes.

All current author results are source/derivation evidence. No new Python,
HIA, native or Torch execution is claimed by this preparation. Actual failures
and incomplete outputs must be preserved; a source PASS or an uploaded archive
cannot supply missing behavioral qualification. The canonical/default runtime
and global coverage or acceptance counts remain unchanged.

## Canonical low-rank matmul gradient references

The four appended trajectories preserve all preceding 28 case objects. Their
113 actions and 62 captures per side keep the original rank-two triple matmul,
explicit seed, repeated gradient reads, clear/held-gradient checks, close/GC
and native generation checks, and retained accumulation with an old public
gradient still alive. All 32 cases, 408 actions, 220 captures and 16 host-only
boundaries per side remain required.

The source-owned operand domain starts with Runtime.tensor leaves of rank 0..4.
Successful tracked public32 outputs retain their original inline workspace and
hold. Those nonzero descriptor fields exclude the new selected-DAG layout;
the separate rank-n selector requires a parent rank greater than four. This
also holds for successful zero-element tracked descriptors. Consequently the
admitted public91 route is the original canonical publication. A repeated live
gradient returns the same wrapper with no extra public41. Tracked matmul
outputs still remain eligible for the next matmul. Other operation results,
gradient wrappers and untracked matmul results are not silently admitted as
new matmul operands.

The original failed run 50533530899 is preserved. Its case29 action34 received
public57 status10 at frame1847 while the fixture wrongly required7. Full current
legacy source and the recovered Owner snapshot establish the route: retained
inline metadata makes the selected-DAG selector decline, and the old saved-state
preflight returns exactly10 after release. The repaired fixture changes that
single status from7 to10; RuntimeError, all numerical literals and every Owner
rollback requirement are unchanged. The historical case already required10.
The pure reader requires the full exact refusal sequence [5,2,5,2,2,10], with
zero additional acquired-reference balances. It still accounts for every real
release, queued finalizer, new public generation, final native census and EOF.

Retained backward reserves a new private gradient descriptor. Accumulation reads
the old binding and writes the new descriptor before retaining the new binding
and releasing the old binding reference. Clearing a binding does not clear an
independently held public reference. The source supports the required held
gradient behavior; cases30..32 still require fresh actual execution and are not
declared passed from this source review.

The two production _grad balancing branches and their primary-error/cleanup
handling are unchanged. Their selected getter behavior remains covered by the
same ten explicit non-native fixtures, and is not enabled for this finite
low-rank production domain. Two new explicit non-native controls call the
complete production _matmul and _grad methods: three tracked matmuls followed by
two canonical reads must send no balancing release, and an untracked result
must be refused as a chained operand before another request. They create no
Runtime, Session, Owner, HIA process or Torch tensor. Complete records for all
twelve controls are checked independently by the pure reader.

The 1861 recovered original request/response frames were checked against every
terminal journal event without another native execution or archive expansion.
The wider interrupted 222-file intake remains incomplete; this repair does not
claim its unknown batch was received. The full selected HIA source bodies,
source derivations, failed fixture and original evidence are retained.
Actual behavior on the repaired package, both cold images and the pinned Torch
reference remains required. No canonical/default runtime or global count is
changed.
