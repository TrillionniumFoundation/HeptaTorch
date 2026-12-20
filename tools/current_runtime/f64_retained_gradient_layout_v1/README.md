# F64 retained nonleaf gradient layout

This candidate fixes an observed layout mismatch for a retained gradient of
`x.transpose(0, 1).clone()`. The old 4fac image produced the correct values but
kept transpose strides `[1,3]`; fixed Torch 2.15.0+cpu requires contiguous
retained-gradient strides `[2,1]`. The mismatch remained after a second
backward. Three F32/contiguous controls already passed and are kept unchanged.

## Exact native change

One call in the complete `f64clonejoin_previous_backward` body changes from
`f64ad_accumulate` to the existing `f64binaryad_retain`, after the original
nonleaf retained-row/flag check. That existing helper copies the first
contribution with policy 2 into a contiguous gradient and uses the existing
retained sum on later contributions. The leaf path, seed propagation, original
release path, retain helpers and binary implementation remain byte-for-byte.
The packet contains the entire old/new body, its exact inverse, generator,
source materializer, original source admission and observed build report.

The parent source is
`fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141`;
the candidate is
`f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903`.
There are 3,752 projected functions, zero additions, one changed unit (18),
and unchanged 32,482/32,768 external calls. All 14 original limits remain.

## Actual results

A fresh original-builder cold run completed all 31 compiler processes and the
linker, without reused objects. Its 13,836,288-byte image is
`3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2`.
All four frozen layout/repeated-backward cases pass, together with the
unchanged 41 mean cases, six scalar-view compositions and 168 regressions:
219/219 in this physical scope. All four fixed Torch reference cases pass.
The complete recorded initial and two-backward observations agree between
native and Torch, including values, shapes, strides, gradient flags and seed
preservation. The old native 3/4 result and both failed stride checks remain.

Reference interpreter/module/_C/version bytes and physical before/after
identities are recorded in the actual Torch report. This is a new finite
reference using its separate finite-oracle lock, not a full installed-wheel
qualification or a transfer of original35 reference custody.

## Verify and reconstruct

Run `python -I -S -B verify.py --output NEW_REPORT.json`. To independently
reconstruct and invert the complete projected source as well, add
`--basis-source /absolute/path/to/fe23/runtime.hepta`.

For a new build, run `source/generate.py --source FE23_RUNTIME --output DELTA`,
then `source/materialize.py --basis-source FE23_SOURCE_DIRECTORY
--basis-build FE23_BUILD_JSON --builder ORIGINAL_BUILD_PY --delta DELTA
--output NEW_SOURCE_DIRECTORY`. The materializer checks the exact parent
manifest/build, the unchanged builder, all 31 complete unit inverses and
original limits. Use the archived original compiler/linker and builder to
compile the resulting source in a new output directory. The observed H
controller is retained as an execution record; its explicit historical paths
are not silently rewritten by the source materializer.

## Custody boundary

This small packet contains complete implementation source, before/after bodies,
fixed fixture/runner, complete finite reports, original build/source reports,
and authoritative operator request/status/stream records. Complete native
products and all per-case raw process/frame originals remain under the sealed
H task root and are being transferred in a separate complete-custody packet.
Their hashes in a report do not substitute for that pending raw transfer.
Source33, original35, default runtime and full PyTorch rewrite qualification
remain false. The immutable parent implementation and its failures remain in
their own source and evidence namespaces.
