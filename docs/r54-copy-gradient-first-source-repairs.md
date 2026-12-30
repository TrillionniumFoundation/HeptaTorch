# Copy-gradient source repairs from actual failed Owners

The original 112-case copy probe exposed 32 real failures: 16 retained-gradient failures, 8 F32 strided-input failures, and 8 F64 strided-input failures. This checkpoint preserves the first isolated HIA repairs, complete failed native snapshots, original function bodies, and complete source-interpreter traces.

## Two production functions changed

`retained_enable` now admits the exact high-rank F32/F64 copy node kind 43 through the existing complete graph validator before applying the original retained-row update. Original ordinary and strided paths remain recoverable byte-for-byte from the whole function inverse. For the actual case018 snapshot, the original function returns status7; the candidate succeeds and changes exactly byte139512 from0 to1. A repeat call and complete graph/header/descriptor validators leave all state bytes unchanged.

`r45_leaf_view_route` admits a low-rank F32/F64 leaf only after the original complete leaf validator succeeds. With the actual F64 case058 root, full view construction and all parent/root/view/chain checks succeed for derived rank5 and rank64 geometries. Ten malformed descriptor controls are rejected without writes. The geometry inputs are derived from recorded case definitions; they are not represented as captured native wire frames.

Together these source changes add91 instructions and20 blocks, change4 of110 physical source files, and leave106 files and4468 of4470 function bodies unchanged. The original64-unit source gate, ABI/import/export ordering and dependency graph pass under all14 original limits. The small-integer logical-not change is a separate generation.

## Complete evidence retained

The three actual Owner captures are436880 bytes each, linked to their original native frame labels, indices, census records and immutable binary-read responses. Root verified their full XZ extents and hashes against the actual supplied Git blobs. All10 trace/body/derived-state envelopes have a single exact zlib stream and full compressed and decoded hashes; no trace was shortened. The complete199 original function bodies called by these traces were independently matched against the entire4470-function runtime.

Root also reconstructed and reversed all changed source files, checked every original and candidate member identity, and re-read all110 original files after verification. The source interpreter has no external call cuts and rejects unsupported instructions. The earlier unsupported-opcode diagnostic remains recorded separately from the later complete runs.

- [Executable HIA candidate and complete local checks](../tools/current_runtime/r54_copy_grad_fix_v1).
- [Root complete source/trace review](../tools/current_runtime/r54_copy_grad_fix_v1/ROOT_LOCAL_REVIEW.json).
- [Complete source gate record](../tools/current_runtime/r54_copy_grad_fix_v1/build-v1/COMPLETE_SOURCE_CHECK.json).
- [Explicit first-milestone scope](../tools/current_runtime/r54_copy_grad_fix_v1/MILESTONE.json).

## Still open for this checkpoint

The F32 strided root still rejects in this first candidate, and its strict workspace/gradient bridge is being repaired separately. These results come from complete HIA source interpretation of real snapshots; this candidate has not yet run as a new native image. The unchanged original112-case native probe, actual image/stack measurements, and full SOURCE acceptance remain required. The old image's4096-byte headroom is not a qualification for this changed source.
