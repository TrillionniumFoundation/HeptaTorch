# Explicit no-grad native state copy (opcode 60200)

This component adds a native HIA byte-copy primitive for a later state-loading integration. It accepts same-shape, same-dtype public tensors in one existing Owner session. The destination may be an existing `requires_grad=True` leaf, including the storage/Version arrangement used by a Parameter. Copying requires the explicit `no_grad=True` argument. No Python arithmetic, gradient calculation, or tensor-value fallback is used.

The package is **SOURCE only and native execution is disabled**. The committed contract has `native_execution_enabled=false`, no actual source qualification and no actual image. The new workflow performs only isolated CPython source validation and original HIA source checks. Compilation of a new native image, the new process/Owner tests, and the pinned Torch comparison are separate future gates.

## Baseline and the actual missing behavior

The existing main snapshot `075f42d31db9c441afa9fe942adda08f5ed9e6e0` supplies complete Module, Parameter, parameter/buffer registration, shared-child traversal and `state_dict` source. Its public interface does not implement `load_state_dict` or this mutation primitive. Those files are copied unchanged into `basis/` for explicit provenance; this package does not pretend that the main-only Module layer is already integrated into the continuation branch.

The HIA parent is the complete 3908-function, 64-object source at continuation `07e1c58bf050c8dc4ab0e456acbaed350d6f0db7`. Root subsequently observed main `0e636fb4b5d7405183409a8a52c733094d167fe1`, whose unrelated public192 files did not change these dependencies. The fixed 075 snapshot is not described as the current main head.

All prior operators, constructors, Owner functions and old numerical/lifetime predicates remain in their original bodies. Only the existing command router is replaced by a two-way dispatch. Its complete old body remains as `state_copy60200_previous_command`.

## Native protocol and public adapter

The exact eight-word HTORCH03 command is:

```text
60200, 1, 1, destination_capability, source_capability, 1, 0, 0
```

The six accepted public dtypes are F32, Bool, I64, F64, F16 and BF16, with byte widths 4, 1, 8, 8, 2 and 2. Rank is 0 through 4. Shape, element count and dtype must match exactly. The internal scalar dtype 3 is refused.

`public.copy_state_(destination, source, no_grad=True)` uses the pinned TensorSession's existing gate and handle checks, sends one native command, requires the canonical destination capability and an empty payload, and returns the same destination object. The actual original `TensorSession._handle` function is extracted and compiled by the CPython source controls. Mock command responses in those controls are explicitly non-native.

The response's value is descriptor offset **+192**, the original destination public capability. It is not a Version counter. The shared Version token is descriptor **+224**; its current word is offset **+16** in the live Version row.

## Copy and ownership semantics

The operation preserves destination Storage, public capability, dtype, shape, strides, storage offset, requires-grad state, existing graph/history, and reference/hold counts. It creates no autograd edge. Existing gradients are preserved. Successful mutation increments the shared Version once, so a Saved tensor holding the old version must subsequently report the original stale-version error.

Source zero strides are supported. Ordinary destinations must pass the original non-overlapping-layout predicate. Self-copy and identical mappings skip the byte loop; zero-element tensors also skip the byte loop. All three cases still pass the Version overflow precheck and increment the shared Version on success. A data no-op is not a Version no-op.

For different mappings of the same Storage, this initial primitive accepts disjoint complete physical spans. Other overlapping spans are conservatively refused; temporary buffering for the general overlapping `copy_` target is not implemented.

The byte loop uses unchanged `taddr`, `typed_load` and `typed_store`. It preserves raw bits, including negative zero and NaN payloads. All shape/dtype/layout/bounds and Version checks occur before its first data store. The complete source argument and original helper bodies are recorded in the accompanying address/transaction evidence.

That argument assumes an existing valid Owner produced by the original constructors. It does not claim that public handle lookup exhaustively validates arbitrary corruption of private cached descriptor pointers. The new byte loop writes only admitted Storage data; it does not change the Version row, geometry or allocation metadata. The already checked Version bound therefore remains valid at the final original `bump_version` call.

The entire original ten-function Owner module remains unchanged. Ordinary request execution takes place in its trial buffer. A later ordinary error drops that trial and preserves the original Owner, rolling back both data and Version. Existing special retained/Saved semantic-error commit paths and all original post-command checks are preserved separately.

## Source and build population

| Property | New source |
| --- | ---: |
| Core definitions | 3,917 |
| Original core definitions preserved | 3,907 byte-for-byte plus the whole old command under its new alias |
| New helper definitions | 8 |
| Objects | 64 |
| Whole unchanged source units | 63 |
| Changed unit | main_callforward_3908_v1_60 |
| Changed-unit definitions / signatures | 57 / 131 |
| Changed-unit blocks / instructions | 460 / 1,992 |
| All calls | 43,647 |
| External calls | 32,756 |
| Strict external-call gate | less than 32,768 |

Original packing limits of 65 definitions, 1,000 blocks and 3,600 instructions per core unit remain. Original source/object limits and the 8 MiB stack budget with 4,096-byte reserve remain. This profile explicitly uses the already existing image16 linkers: the session launcher is HIACGS01; the separate owned-entry qualification tool is HIASTKR1. Their identities are not interchangeable.

The qualification-only probe joins all ten unchanged Owner function bodies with the exact original Generator131 probe body. It uses 63 cold objects plus one joint object, still 64 objects and 32,763 external calls. Its two extra preparation processes are recorded separately from the original two cold builds' 130 processes. The old 65-object arrangement, the old three-argument tensor RNG probe, and older 8 MiB tool identities are not substituted.

## Required tests and complete reports

The fixed fixture contains 50 state-copy cases: 36 successful cases shared with the reference and 14 native protocol refusals. Five additional graph/lifetime cases make 55 cases per cold image. They cover all six dtypes, rank 0–4, noncontiguous/gapped layouts, source broadcasting by zero stride, aliasing, self/empty copies, tracked leaves, a tracked nonleaf, existing gradients, Parameter-style shared Version, stale Saved data, held-gradient lifetime and release.

The disabled native gate requires:

1. Two independent 64-object cold builds, with complete per-object ELF/call relocation and stack checks, matching whole objects and images.
2. All 55 cases on each cold image in persistent Owner sessions, retaining complete wire bytes, full Owner observations, mutation restrictions and final lifetime cleanup.
3. Seventeen separate original owned-entry probe processes, including too-small output capacities, success at the exact minimum, Version overflow for nonempty and empty/self copies, malformed affine geometry, and a later-command rollback.
4. An actual pinned private Torch process for the 41 shared semantic cases, using the existing complete provenance, supervisor, EOF, strict stderr and reference custody helpers.
5. All 82 exact comparisons between both native runs and that reference, with complete success/failure outputs.

These populations are required future execution, not reported accomplishments. The fourteen native protocol refusals are not misrepresented as general Torch refusal semantics. The original Module tests are retained as source provenance; they are not newly qualified on this image by copying their files.

## SOURCE entry and workflow

The new workflow is `.github/workflows/hia-main3908-state-copy-source.yml`. It has three actual steps: immutable checkout, isolated CPython source gate, and unconditional complete artifact preservation. It binds 112 complete inputs, compiles every Python source before application imports, runs the source checker under a 600-second limit, and rechecks all seven physical file fields and complete contents.

The source-only command is:

```sh
python3.12 -I -S -B tools/current_runtime/main3908_state_copy_v1/check_source.py \
  --contract-sha256 15005e8af2c77464d08891712cc05bbf40b404994b96ea890127fe8bc2d111f3 \
  --output /absolute/fresh/state-copy-source
```

The checker first re-applies the original complete source parser/ABI/Owner gates to all 64 parent units and all five original aggregate parts. It derives the new aggregate and single changed unit with full inverses, checks the whole import graph and strict call budget, and emits the separate complete Owner/probe composition. It executes only clearly labeled non-native adapter and finite fixture controls. Complete stdout, stderr, reports, source derivations and failures are retained.

`native_gate.py` is a later explicit entry accepting the admitted source output, fixed compiler, session linker, independent runtime linker and its full tool-build report, private reference interpreter, and a fresh output directory. It rejects the current disabled contract. No workflow in this package silently enables it.

## Remaining scope

The primitive is a building block for state loading. Full `Tensor.copy_`, casting, general shape broadcasting, temporary-buffer overlap semantics, cross-session copy, Module integration, missing/unexpected-key policy and complete `load_state_dict` behavior remain open. The published source and finite fixtures must not be used to claim those targets complete, or to transfer an older image's qualification.
