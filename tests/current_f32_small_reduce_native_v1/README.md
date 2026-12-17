# Bounded actual F32 reduction and training validation

This isolated gate reconstructs the exact pinned main 3204 parent, constructs the
bounded 3205 successor, builds the parent and two candidate images, and runs the
thirteen unchanged recipes against actual native processes and the fixed private
CPU Torch reference. It does not reuse the source model's qualification.

## Numerical scope

Five selected trajectories exercise finite F32 rank-one reductions with counts
five through seven: dense cancellation, stride two with offset one, counts six
and seven, and zero stride. The first trajectory also observes two actual
backward results and gradient clearing. The comparison uses the original full
tensor observer, including logical words, whole physical storage, offsets,
strides, versions and autograd metadata. Native implementation-specific gradient
function names are compared only by their presence; all numerical bytes remain
exact.

The reference must report both actual CPU-capability observations as AVX2. Its
version is the fixed 2.15.0+cpu wheel at Torch commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. The targeted floating-point order is
that implementation's F32 row reduction. It is not a promise that every Torch
CPU dispatch, release, dtype or reduction shape uses one universal order.

Five unselected boundary trajectories cover count four, count eight, rank two,
rank zero and an empty rank-one input. Their parent/candidate complete responses
and complete Owner state bytes must remain equal. Three original protocol
refusals keep the exact status sequence 2, 7, 4 and complete transactional
rollback. These eight trajectories do not acquire a wider numerical Torch
qualification through this gate. The HIA guard does not exclude nonfinite
values; this thirteen-recipe numerical evidence is finite and leaves nonfinite
qualification open.

The planned population is exactly thirteen recipes, twenty-six independently
initialized native processes, 206 nonempty request frames plus twenty-six empty
initializers, 232 complete frames, 244 complete Owner reads, and six actual
refusals across parent and candidate. These are source-defined counts, not an
assertion that native execution has happened.

## Actual execution and custody

The whole original Runner, protocol Session, OwnerSession, Owner CAS writer and
reader, ProcessTree supervisor, and original native observer bodies are
retained. Each original Runner performs its own empty initialization. Every
request and response, full Owner buffer, live observation, witness, CAS block,
process stream, and EOF result is retained and independently read back. The
failure-only adapter records partial construction and actual response facts
without turning an attempted launch into a verified execution. The original
success finish path remains unchanged.

The cold binder rereads the original registered3128 to3204 to3205 admission and
complete current source bodies, original compiler/linker/bootstrap inputs and
process streams, complete partitions, object files, image requests, stack
receipts and all three ELF images. It preserves the exact parent 60-unit and
187-product manifest. Candidate unit/product/image identities are derived from
actual complete receipts. The two candidate images and all paired products
must be byte-equal and independently materialized. No candidate image hash is
guessed in the static contract.

The staged test repository is a fresh copy outside both original checkouts.
Every staged and original source is read again with its complete physical
record at the end of staging. The fixed original reference uses a fresh private
venv outside the retained source/evidence roots. Its lexical
bin/python3.12 entry is used for execution so the private environment is
preserved; the original custody helper independently resolves the actual
interpreter bytes.

Only the four original installation/materialization interfaces are reused:
fixed Torch installation, fixed support installation, independent wheel
materialization and installed-member preparation. This does not claim that
the entire historical current-runtime oracle workflow step was copied; that
step also contained a separate import preflight. The new actual reference has
the original complete custody checks and zero-stderr terminal gate.

The complete original reference helper runs begin before Torch import, sets
ATEN_CPU_CAPABILITY there, checks the original eleven provenance predicates,
and verifies all 12,567 immutable installed members. The new reference and pure
reader additionally require both actual AVX2 capability observations. The
original reference child remains limited to 300 seconds and is supervised by
the unchanged ProcessTree. The native application child is limited to 1800
seconds; pure replay, qualification and cold binding each retain 900 seconds.
Original source/compiler/build limits are unchanged. Attempted and verified
execution facts are separate, including failures before a complete import or
native initialization can be confirmed.

## Complete archives

The original cold archive still retains and fully rereads every original
source, compiler input, native product and process receipt. A separate complete
application archive retains staging, all actual native/reference/pure reports,
all response and Owner CAS bytes, process streams and failure receipts.

The private environment is copied in full into the application evidence as
readonly ordinary files before TAR creation. Original venv links are recorded
by exact link text, physical identity and resolved source identity; only the
original lib64-to-lib and interpreter aliases are admitted. The archive adds
no TAR symlink entries. Full private-file snapshots, the exact private
inventory, and every TAR member's complete SHA256 are retained on success or
failure. A failed setup can therefore retain the files it actually created
without inventing completed stages.

## Source admission and limits

The source gate reads the complete local namespace, all seventeen original
test/reference inputs, and all twenty-two actual source/cold producer inputs.
The workflow retains the original 625 fixed build inputs and adds the
seventeen test/reference inputs, giving 642 fixed paths. It verifies complete
actual Python CodeType values, both protected original observation bodies,
the full failure-adapter derivation, and all eight whole archive-source
transformations with forward, global-inverse and positional-inverse checks.

Its two positive and six rejection controls exercise full framed transport
and exact F32 byte comparison. They are source/host controls, not native or
Torch qualification. Existing fixture requests and expected errors are
unchanged.

Static contracts keep candidate image/source identities unset and global
qualification HOLD. A successful actual join can qualify only the bounded
finite thirteen trajectories. It does not declare a complete PyTorch rewrite,
general training compatibility, all reductions, nonfinite semantics, or a
new qualification for unrelated historical artifacts.
