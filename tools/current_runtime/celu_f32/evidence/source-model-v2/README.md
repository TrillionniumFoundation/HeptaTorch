# CELU source model: preserved failure and corrected result

This evidence covers interpretation of the actual HIA arithmetic and layout
functions. It grants no native runtime qualification. The full tensor allocation,
SavedTensor, Owner transaction and dispatcher paths still need native execution.

## Actual results

The original 1,093-function draft was executed against all 1,600 frozen reference
cases: the original 1,360 cases, 128 scalar/empty cases and 112 reciprocal-boundary
cases. Its process ended with authoritative exit 1 after completing the full
corpus. There were 685 F32 word mismatches in 34 cases. Every mismatch came from
negative-NaN alpha `0xfff8000000000456`: the generic reciprocal had discarded the
NaN sign. Forward/direct-gradient layout and parameter-refusal phases matched.
All original failure records and complete per-case comparisons are preserved.

The revised draft changes exactly `native_celu_forward_inverse` and
`native_celu_backward_inverse`. They preserve and quiet NaN before the generic
division route. Every other one of the 1,091 function bodies is byte-identical.
The included inverse proof replaces both complete revised bodies with the
complete original bodies and recovers the entire original aggregate byte for byte.

The revised model completed all 1,600 cases with authoritative exit 0, both stream
EOFs, no stderr and no timeout. All 32,730 F32 words matched exactly, including NaN
payload/sign and signed zero: 16,370 forward words and 16,360 direct-gradient
words. All 1,264 forward layouts, 1,224 direct-gradient layouts and 1,600 parameter
refusal phases matched. The unchanged 112 boundary cases include the 40 cases
where forward succeeds but backward must refuse the rounded-alpha reciprocal.

The checker executes the unchanged `run` AST from the pinned HIA interpreter
`6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9`.
Only `dptr`, `getw` and `putw` are provided as memory primitives. Arithmetic uses
the original HIA integer bodies; no host floating-point/libm function replaces
them. Memoization is confined to functions whose complete transitive call graph
is closed and contains no memory primitive. The full 65-function call graph,
every body digest and all memoization decisions are recorded. An additional
outer-forward check exercises the actual zero-alpha entry and refusal path only.

The v2 checker is derived from the v1 checker by changing source identity,
metadata location and output location only. Its complete byte inverse is included.
All reference inputs, comparisons, strict NaN predicates and interpreter AST stay
unchanged. All 131 complete source/reference/provenance inputs were reread and
matched before and after each model run.

The report retains 149 raw64 diagnostic differences from an extra direct call
to the unchanged generic `div64`. Those diagnostic calls are not the revised
CELU NaN-preserving wrapper path. The required forward/direct-gradient word,
layout and refusal comparisons execute the actual revised CELU helpers.

## Fixed reference and remaining runtime work

All four complete reference studies are preserved, including the separate 12
SavedTensor-version versus reciprocal-overflow priority observations. Those 12
reference observations show SavedTensor version rejection takes precedence when
both errors apply. They are not counted in the 1,600 interpreted word/layout
cases; this model did not execute the complete SavedTensor transaction path.

Each reference study retains its actual process, all eleven original provenance
checks, complete installed-member custody before/after, raw parameters, all
observations and input/source manifests. The fixed oracle commit and project
target commit remain distinct. Global API/numerical equivalence is not claimed.
The model executes neither Torch, native code nor compiler/linker processes.
No earlier image's native PASS is transferred to this component.

## Complete evidence archive

`complete-members.json` records every original relative path, complete byte size,
SHA-256 and mode. `archive-index.json` records the exact new container digest and
ordered binary parts. Reassemble those parts in listed order, verify the full
container digest, then run `restore.py` with independently supplied archive and
manifest digests and a nonexistent output directory. The archive contains one
complete object for each distinct content hash; its full member map reconstructs
all original paths. Restoration creates separate regular single-link files and
preserves every file's original bytes and mode, even when contents repeat.

The complete member roundtrip was actually executed. The path/duplicate/mode/size
refusals and existing-output refusal also executed. Original source and evidence
files were reread after packaging and left unchanged. This is a new content-
addressed container; its SHA is not claimed to equal an earlier tar archive.
Binary transport status is recorded separately from the successful local
roundtrip. The key human-readable reports are also included outside the archive.
