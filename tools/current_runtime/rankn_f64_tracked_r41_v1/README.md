# Native F64 rank-N tracked as_strided

This package restores the native binary64 tracked `as_strided` implementation
against source commit `213155c52b91337599487b30ba97eb269785e9f6`. The original
frozen 32-case suite now passes **32/32**, including its twelve previously
failing F64 tracked cases. Its 32 lifetime checks and complete wire replays
pass. The unchanged eight-case multiview suite also passes **8/8**.

These results were obtained with one complete cold HIA build: all 42 native
objects were compiled anew, using the existing compiler, linker, source
checker, stack checker, and limits. The exact image is
`ecbedf1a8f48ddfb192449aecbd61a23084f063d199d21547204813e9d741be0`.
The source aggregate is
`e3531686702130ea986652a93570a6c6df6920cdeff931f0ae1db4b60826a480`.

## Native behavior

The existing rank-N geometry and graph validators now admit the F64 tracked
view path alongside F32. Element addresses, storage extents, gradient
allocation, scatter, overlap normalization, accumulation, and finite-value
checks use the correct four- or eight-byte width. F64 arithmetic uses existing
native binary64 primitives and reduction helpers.

Leaf gradients accumulate in their existing public object. Retained nonleaf
gradients receive a fresh binding, preserving the bytes of held older
gradient aliases. Root membership checks cover tracked F64 views, and public
metadata queries and backward share the proper view-refresh path. Explicit
public release preserves dependent views and validates the root before
removing a tensor row. Clearing a supported F64 rank-N gradient through
`tensor.grad = None` follows the existing unbind and collection protocol.

Rank, geometry, owner, incarnation, version, storage, reference-count, and
finite-seed admission checks remain part of these paths. The frozen suite
tests ranks 5 and 64 with identity, dense, transpose, offset/gapped, overlap,
empty, no-grad-created, and untracked scenarios.

## Exact source restoration

The seven release files are `apply.py`, `INPUTS.json`, `CONTRACT.json`,
`functions.json`, both `manifest-*.json` files, and
`unit-layout.json.gz.b64`. The reader verifies the whole source, tool, unit,
and function pins. It reconstructs the complete target tree and checks the
complete inverse before returning. The Python reader performs source
restoration; tensor arithmetic and autograd execute in the native HIA image.

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_tracked_r41_v1/apply.py \
  --basis /absolute/capacity-source-tree \
  --output /absolute/new-source-tree

python3 -I -S -B tools/current_runtime/rankn_f64_tracked_r41_v1/apply.py \
  --basis /absolute/new-source-tree \
  --output /absolute/new-reversed-tree \
  --reverse
```

The output includes `tools/current_runtime/source/`, the unchanged build and
stack-inspection tools, `SOURCE_INPUTS.json`, and `apply-report.json`. Both
directions have been executed successfully. All 46 core source and tool files
match their corresponding complete trees byte for byte.

There are 33 modified functions and five added functions. Other complete
function bodies remain unchanged. Whole-function placement maintains 42
units; external calls are **32,764 / 32,768**, compared with 32,712 in the
basis. The complete source contains 3,946 functions, compared with 3,941 in
the basis. No native limit was raised.

## Qualification and remaining work

`QUALIFICATION.json` binds the source, image, forward/reverse reports,
unchanged frozen drivers, and archived complete qualification evidence.
The committed [core-v12 evidence archive](evidence/core-v12.tar.gz) includes
the exact source transformation and cold build reports, original 32/8
observations and traces, and independent 16-case results and traces. Its
member index and complete archive identity are recorded in the qualification
summary. The native executable is reproduced from source rather than bundled.
An additional independent F64 regression population passes **12/16** semantic
cases, **16/16** lifetime checks, and **16/16** wire replays on the same cold
image. The four remaining semantic cases are the two ranks of strided
external seeds and tracked high-rank multiplication with saved-version
validation. Those are subsequent implementation work. The original 2,130
legacy cases and 14 controls are reserved for the next cumulative candidate.

An earlier cold qualification attempt was interrupted by exhausted disk
space; a subsequent temporary attempt was interrupted when the execution
environment went offline. Their incomplete results are not counted as
passes. The completed cold run was repeated, and its full evidence archive
was saved to persistent workspace storage before the temporary process
exited. This package makes no claim that the full PyTorch rewrite is complete.
