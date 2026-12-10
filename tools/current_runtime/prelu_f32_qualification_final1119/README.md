# PReLU CPU F32 qualification

Native qualification is pending until the final combined candidate is sealed,
its one physical cold pair passes full admission, and every producer and pure
replay gate completes on the same executable. Source, reference-only and source
interpretation results do not qualify native execution.

The fixed corpus contains **11,152 cases and 9,767 first backwards**: ranks zero
through four; scalar/shared/per-channel and empty weights; all four input/weight
gradient masks; independent strided leaves and tracked views; shared Storage;
same-node double edges; complete 16×16×16 special-word operand combinations;
vector tails, reduction boundaries and R=1 signed-zero cases. Public input and
weight gradients include full metadata, physical storage, root holes and
independent `autograd.grad` value comparisons. **103 lifecycle cases**, **57
shape/dtype refusals**, and separate actual OS-limited forward and backward
allocation refusal/recovery gates accompany the matrix. Dtype refusals delimit
this F32 implementation; they do not claim PyTorch rejects other dtypes.

The oracle commit is `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the project
target remains `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Whole-commit API or
numerical equivalence is not asserted. The worker must pass the original eleven
provenance predicates and both complete 12,567-member installed-wheel inventories
under its paired oracle lock.

`gate.py` supplies the new two-input observations and native predicates. Its
entire numeric comparator and metadata checker preserve the GLU/Mish helper
function bytes. Finite tolerance remains 2e-7 absolute plus 2e-6 relative. NaN
classification, infinity sign, signed zero and public metadata are exact; NaN
payload equality is not claimed. Private intermediate cotangent metadata is not
claimed to be directly observed.

Both saved input Versions are tested independently, including when only the
other input needs a gradient. A new forward on the same views must recover after
mutation while the old target still refuses. Repeated backwards check gradient
object/Storage/Version reuse and old retained aliases. Atomic errors compare the
complete raw Owner. Engine opcode58 diagnostics preserve public state and the
exact graph77 payload without assuming private engine progress is transactional.
Owner audits cover construction, both edges, publication, recovery and release.

The producer, pure reader, source bridge and coordinator record complete source
transformations and exact inverse reconstruction of the original GLU custody
framework. This reuses infrastructure, not GLU numerical qualification. The
reader executes neither native nor Torch and prohibits process execution and
`/proc` access. It consumes all requests, responses and physical Owner sequences,
replays the PReLU predicates and full numeric counter dictionary, and rereads
complete source/cold/evidence/wheel identities.

`seal_candidate.py` requires explicit full project, source-contract and HIA
SHA256 pins. It refuses an existing sealed contract, verifies the complete
source inverse to original800, and executes eleven source tuple refusal controls.
`run.py` requires an externally pinned final pair report, both complete build
receipts, identical actual executable bytes, paired logical oracle Python/lock,
and externally pinned qualification contract and runner. Every nonzero exit,
timeout, missing required output or changed identity fails the run.

No result here establishes full PyTorch, higher derivatives, other backends or
other dtype support.

## Explicit private scalar fixture correction, version 2

This package preserves its sealed predecessor and the cancelled dependency waiter, which never started native execution.
The predecessor attempted to construct private dtype3 through typed factory97.
The fixed ABI exposes public F64 as dtype4 and permits private dtype3 only as
a rank-zero wrapped scalar reached through F32 parent ->114 ->107. Its direct
view operation is also refused. The corrected fixture therefore changes only
the private3 input geometry to rank zero and its raw storage to one 64-bit word.
All non-private inputs, all expected rejection statuses, all positive numerical
cases, and every lifecycle and resource predicate remain unchanged. All original
55 GLU or57 PReLU rejection roles remain, including separate dtype3 and dtype4.
The constructor checks the actual descriptor, dtype, complete physical bytes,
shape and Version before submitting the operator, and releases all three
factory dependency handles afterwards. It never writes native memory.

`refusal-fixture-derivation.json` contains the exact full-file inverse for every
changed source and the complete old/new refusal rows. Source controls execute
those inverses and tamper refusals. The copied complete canonical ABI sources
are individually pinned. Existing producer, pure reader, positive gate functions,
and all lifecycle/resource source files remain byte-identical. A new contract
and a new full native execution are mandatory; no old partial run is qualified.

### Source binding revision3

The executed revision2 source sealer correctly rejected a stale source_controls.py hash in input-contract.json before native execution. Revision3 updates that one metadata field to the complete existing source-control driver digest. The revision2 sources and failure remain immutable. All gate.py and cases.py bytes are identical between revisions2 and3, including the corrected scalar fixtures. The full original contract inverse and the exact revision2 input-contract inverse are both verified.
