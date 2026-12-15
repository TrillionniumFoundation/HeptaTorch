# Reuse the published repeat correction on the dual-engine sources

The actual 2,004-case repeat comparison found a concrete failure in the frozen
2,154-function runtime. Its twentieth input is an empty Float32 vector repeated
by `INT64_MIN`. The fixed CPU Torch reference rejects the argument, while that
native image returned success and allocated an output. The original native
comparator failed normally; its failure, request, response and complete Owner
captures remain preserved. This package does not modify that image or its
recorded failure.

The correction is the already published complete
[`rankn_repeat226_shape`](../repeat_empty_guard_v1/shape.hepta) helper from
HeptaTorch commit `25fde0e9d2ecf5e2ed54114af847992157bcb81f`. The existing helper
is byte-identical in both frozen parents below. This package reuses the
published replacement without changing its HIA instructions.

| Source | Functions | Complete source SHA-256 |
| --- | ---: | --- |
| Frozen dual-engine parent | 2,154 | `96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9` |
| Corrected dual-engine source | 2,154 | `70baf006deca8109170069746e98f8ad541f4f0a8e1ff4acbd8bed2e928ca7a9` |
| Frozen dual-engine plus roll parent | 2,174 | `4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac` |
| Corrected dual-engine plus roll source | 2,174 | `34ed706154b41332920a7aab3954879df23f3e0730ef444e2b3c63ae04d9e08e` |

The original helper is 4,645 bytes with SHA-256
`537a37fd03ef27e6eed84cb7f92bb263e3a17141327057387730dafd2c63141d`.
The published helper is 5,043 bytes with SHA-256
`643b0aef3f21a1950fc53dbed02b73a5d030b2f2fbe13abc8152837dea86ec14`.
There are no added functions or external calls. Every other function and the
complete function order remain unchanged.

## Admission and exact inverse

`compose.py` requires one of the two complete frozen source identities. It
pins and loads the original published composer, uses its unchanged parser and
published edit bytes, checks the complete original and replacement helpers,
verifies the sole declared insertion and its full inverse, and reconstructs
the complete parent byte for byte. It also checks the helper ABI, complete
external call set, unique SSA names, every branch arity, stable complete input
files and complete output readback.

```sh
python3 -I -S -B tools/current_runtime/layout_actual_corrections_v1/compose.py \
  --parent build/dual-autograd2154-v1/native/runtime.hepta \
  --output build/new-corrected2154-source
```

Use the original 2,174-function `runtime.hepta` for the other admitted profile.
The resulting `aggregate.hepta` can be composed with independently admitted
native extensions before a new cold build. Source admission does not claim
that a runtime was compiled or executed.

`published-source.json` records the full byte, SHA-256 and Git blob identities
of the 15 restored published correction and boundary files. The two locally
executed complete source admissions are recorded in `source-admissions.json`.
The other session's unified2,191 runtime result is not transferred to either
source or any later image.

## Signed factors and the empty-axis ordering

The fixed official [`SymInt.h`](../repeat_empty_guard_v1/upstream/SymInt.h) and
[`SymIntArrayRef.h`](../repeat_empty_guard_v1/upstream/SymIntArrayRef.h) from
PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` define the non-owning
array conversion used by this CPU build. Signed integers in
`[-2^63, -2^62-1]` require a heap representation and fail that conversion before
the kernel multiplies them by an empty dimension. The correction detects the
same unsigned bit interval after each explicit factor read and routes it to
the existing status-2 error block, before the empty-dimension branch.

Small negative factors on an empty source axis retain their observed
behavior, including `-2^62`, `-17`, `-2` and `-1`. Zero and positive factors
retain the original behavior. Existing rank, dimension, allocation, dtype,
autograd and transaction boundaries remain in effect. Complete failed-frame
Owner rollback is checked by the unchanged native executor.

The successor verification package is
[`tests/layout_actual_corrections_v1`](../../../tests/layout_actual_corrections_v1/README.md).
It separately binds the stronger private-installation provenance of the
6,480-case reference and the published recorded 432-case boundary reference.
Neither is presented as fresh local Torch execution.
