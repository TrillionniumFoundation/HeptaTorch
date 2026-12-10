# GLU CPU F32 qualification

This package executes GLU forward and its complete first input cotangent against
the fixed PyTorch CPU oracle. It admits one explicitly sealed native source and
both complete, independent cold builds. A source seal or reference-only pass does
not qualify a native candidate. The final source/ELF identity is supplied by the
combined native candidate and is checked again by the producer and pure reader.

## Fixed inputs and predicates

The original `cases.py` corpus remains byte-identical: **5,914 cases**, including
2,957 first backwards, every legal positive and negative axis of its rank 1–4
shapes, strided/overlapping/zero-stride inputs, singleton strides, channels-last,
empty tensors, offsets, both-half special-value cross products and vector tails.
It includes 898 actual strided-leaf cases created from a no-grad physical base.

An independent, additive contract appends **432 seed-layout cases**, all with a
backward. These cover zero-stride seeds, noncontiguous seeds with storage offsets,
and last-axis broadcasting on both tracked views and strided leaves. The original
5,914 cases form an unchanged prefix. The final matrix is **6,346 cases / 3,389
first backwards**; no existing case is removed or reclassified.

The remaining gates are:

- **55 refusals:** scalar inputs, odd split dimensions, positive and negative
  out-of-range dimensions including both signed 64-bit extremes, and all six
  explicitly unsupported non-F32 wire dtypes. Unsupported dtype refusals state
  the bounded F32 scope; they do not claim that PyTorch rejects those dtypes.
- **35 lifecycle cases:** repeated accumulation, root/view release order, saved
  input mutation and same-view recovery, preserved old saved-input rejection,
  allowed output mutation, valid-prefix transaction rollback, default graph
  release, duplicate gradient-publication release, and release without backward.
- **Two real OS resource tests:** forward allocation refusal followed by verified
  forward/backward recovery; and backward allocation refusal followed by verified
  backward recovery. Each uses the actual native child and a finite `RLIMIT_AS`,
  requires status 3 and byte-for-byte complete Owner rollback, restores the
  original limit, then checks real recovery values and complete cleanup.

Both halves of the input gradient are compared with actual
`torch.autograd.grad` and actual `.backward` observations. Public leaf and retained
gradients are checked with exact dtype, shape, strides, storage offset and bytes,
Version, `requires_grad`, and actual alias/publication behavior. Private incoming
cotangent metadata is not claimed as directly observed. The fixed oracle probe
and matrix observations establish fresh GLU input cotangents as full-C Version 0,
including empty inputs; native public leaf-layout handling remains independently
checked against the reference.

The unchanged strict comparator uses absolute tolerance `2e-7` plus relative
tolerance `2e-6` for finite nonzero F32 values. NaN classification, infinity sign,
zero classification in both directions, zero sign and metadata are exact. NaN
payload identity is not claimed. The complete original comparator and metadata
function bytes are recorded in `original-helper-functions.json`.

## Physical evidence and reference custody

Every native request/response frame, process identity, phase and complete raw
Owner before/after state is captured by the existing frozen transport. Public
Owner audit opcode 53 runs after construction, forward, backward, gradient
publication and release in every matrix case, as well as at process termination.
This checks complete live descriptors, Storage and Version state; it does not
replace those structures with an output-value-only summary.

The producer executes the original 11 strict oracle provenance checks and both
12,567-member installed-wheel inventories. It uses the pinned CPython 3.12,
PyTorch `2.15.0+cpu` build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, the
AVX2 backend and one CPU thread. The project's separate target is
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The three audited GLU upstream
source files match byte-for-byte between those commits; no whole-commit or
whole-PyTorch equivalence is inferred from that observation.

`read_record.py` executes every original native comparison, lifetime, rejection,
resource and cleanup predicate over the complete saved physical stream. It
checks all numerical counters, all native terminal receipts and both EOFs, the
entire execution-file census, all source snapshots, both physical cold builds,
the complete source inverse to original800, and reference/wheel custody again.
An audit hook rejects Torch import, process creation, process-limit changes and
live `/proc` observations. Only the frozen physical replay library's native-image
identity constant is rebound; actual source and image identities remain explicit.

## Execution

First run `source_controls.py` and `source_controls_extra.py` with the pinned
Python using `-I -S -B`. They exercise 13 original and four additional real
source/input tamper refusals and grant source-only credit.

`reference_only.py` and `reference_extra_only.py` run with `-I -B` in a fixed
oracle venv, using that venv's existing shared lock. They retain actual reference
observations and grant **no native qualification**. The environment must set
`ATEN_CPU_CAPABILITY=avx2`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1` and
`OPENBLAS_NUM_THREADS=1` before importing Torch.

After the final combined source is available, `seal_candidate.py` takes the
candidate directory, complete aggregate path, externally supplied project,
contract and source SHA-256 values, and its actual function count. It verifies
the complete source inverse before creating a new `source-contract.json`; an
existing seal is never overwritten.

`run.py` requires both build directories, the externally pinned pair report and
ELF, the oracle venv/paired lock, the qualification contract and runner hashes,
and a fresh output directory. It runs both source gates, all native tests and
the complete pure reader in sequence. Every child has a bounded time budget,
complete stream receipts and failure propagation; timeout cleanup terminates
the whole child process group. There is no automatic retry or partial-pass path.

The bounded result covers the stated CPU F32 forward/first-derivative surface.
It does not close other dtypes, devices, higher derivatives, unrelated operators,
or the full PyTorch rewrite.

## Explicit private scalar fixture correction, version 2

This package preserves its sealed predecessor and the original failed execution.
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
