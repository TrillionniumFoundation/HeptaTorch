# Live dtype audit for the current96 native runtime

The Mish/P1 source admits `int8`, `int16`, and `int32` storage with native dtype
codes 10, 11, and 12. Its final live-descriptor audit still compared each dtype
against the old constant 9. Consequently an ordinary live signed tensor made
`TensorSession.audit()` fail even when creation, filling, and training had
completed correctly. Releasing every tensor before the audit concealed this
defect.

This successor changes the admission predicate in
`halfclone2806_global_dtype_audit` to consult the native `dtype_width` table.
A zero width remains invalid. Every subsequent descriptor, owner, saved-value,
and gradient check is retained. The complete function before and after the edit,
the exact inverse, and the original typed-unit interface are checked by
`apply.py`. There are no Python numerical kernels or client changes.

## Build and qualify

Start with the complete Mish assembly produced by its immutable package entry.
The new output directory must not exist:

```sh
python3 -I -S -B tools/current_runtime/current96_live_dtype_audit_r47_v1/apply.py \
  --base-assembly build/current96-mish \
  --output build/current96-live-dtype

python3 -I -S -B build/current96-live-dtype/source82/tools/current_runtime/build.py \
  --manifest build/current96-live-dtype/source82/tools/current_runtime/source/manifest.json \
  --source-root build/current96-live-dtype/source82/tools/current_runtime/source \
  --compiler build/toolchain-r47/stack-module-compiler \
  --linker build/toolchain-r47/stack-linker-session \
  --output build/current96-live-dtype-cold

python3 -I -S -B tests/current96_live_dtype_audit_r47_v1/qualify.py \
  --assembly build/current96-live-dtype \
  --native build/current96-live-dtype-cold/heptatorch \
  --output build/live-dtype-qualification
```

The compiler and linker are restored by the existing
`tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py`
entry. The full builder compiles all 64 units, links a fresh image, and keeps the
original fourteen limits. Its output is 16,457,728 bytes with SHA-256
`ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c`.

## Actual native regression

The same fixed qualifier was run against the original freshly compiled Mish
image and the newly compiled successor. Both complete reports are retained in
`validation/`; `EVIDENCE.json` binds their inputs and summarizes the result.

| Image | Passing scenarios | Passing checks |
| --- | ---: | ---: |
| Original Mish/P1 | 12 / 30 | 186 / 228 |
| Live dtype audit successor | 30 / 30 | 228 / 228 |

The matrix covers live descriptors for all twelve public storage dtypes, signed
scalar and empty tensors, noncontiguous aliases, shared version identity,
mutation, surviving views after parent release, and F32 training while a signed
tensor remains live. Invalid dtype tags 13, 14, and the largest unsigned 64-bit
value still reject the complete request frame. A valid mutation placed before
that invalid command is rolled back; complete sentinel values and metadata,
subsequent native audit, and recovery are checked.

The qualifier exits nonzero for any failed scenario or check. These executions
use fixed elementary expected values and native invariants; they do not execute
PyTorch. The result closes this live dtype audit defect. Rank-N construction,
transpose admission, complex32 storage, and full PyTorch subsystem acceptance
are separate contracts.
