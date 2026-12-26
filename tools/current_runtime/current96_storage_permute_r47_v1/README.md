# Native storage transpose and permute, current96 r47 v1

This successor changes only `rankn_views_tensor`, the geometry-only opcode 159 path,
for public storage dtype codes 9 through 13: uint8, int8, int16, int32 and complex32.
It builds on the complex32 storage successor and preserves both complete 14-file
Python clients byte for byte. All runtime admission, layout construction, storage
retention and error handling execute in HIA.

## Scope and invariants

The new entry selects only codes 9..13. Every other dtype follows the exact former
entry and body. It requires zero gradient, requires-grad and history fields. An
ordinary source must have both view and flags equal to zero. A retained source
must have both fields equal to one, a valid private root and generation, matching
dtype, Storage and Version objects, and the existing root/view ordering check. The root
must have a known public storage dtype and zero gradient, requires-grad and
history fields. No numerical copy, arithmetic or new autograd path is admitted.

All original axis validation, dimensions, allocation, descriptor construction,
root retention and final descriptor validation remain byte-identical. In
particular, `rankn_views_admit`, `tmv_previous_views_admit` and
`rankn_index_select_admit` are unchanged: numerical-copy users retain their old
dtype admission.

The owning `extra_1` unit already uses all 256 allowed function declarations.
A first attempt adding a `to_view_base_node` external correctly failed the pinned
builder limit. The final implementation adds no declaration. It reuses the
existing `to_view_refresh` import under the explicit dtype 9..13 / flags=1 /
view=1 / noAD gate. On precisely that branch, this function calls the unchanged
`to_view_base_node` validator, then returns one because the dtype is neither
float32 nor float64. It cannot enter version refresh or graph mutation paths.
Only after this succeeds does the new entry read the validated root node field.
`SPEC.json` pins that complete dispatch function, the complete base validator and
its private-root validator so a future change cannot silently invalidate this
reasoning. Invalid roots retain the former status-7 admission refusal and atomic
public command rollback.

The inverse of the single replacement recreates both the entire predecessor
runtime and the entire owning unit byte for byte. The partition still contains
64 units and 4,415 native function definitions; the owning unit still contains
256 declarations. Original compiler/linker limits are unchanged.

## Reproduce

Use a new output directory and a complete verified complex32 assembly, including
`ASSEMBLED_FILES.json`, source82 and both client14 trees:

```sh
python -I -S -B tools/current_runtime/current96_storage_permute_r47_v1/apply.py \
  --base-assembly build/current96-complex32 \
  --output build/current96-storage-permute

python -I -S -B build/current96-storage-permute/source82/tools/current_runtime/build.py \
  --source-root build/current96-storage-permute/source82/tools/current_runtime/source \
  --manifest build/current96-storage-permute/source82/tools/current_runtime/source/manifest.json \
  --compiler build/toolchain-r47/stack-module-compiler \
  --linker build/toolchain-r47/stack-linker-session \
  --output build/current96-storage-permute/native

python -I -S -B tests/current96_storage_permute_r47_v1/run.py \
  --assembly build/current96-storage-permute \
  --reference-assembly build/current96-mish \
  --native build/current96-storage-permute/native/heptatorch \
  --baseline-native build/current96-complex32/native/heptatorch \
  --client-kind matching --output build/storage-permute-matching-test
```

Repeat the test command with `--client-kind canonical` and a distinct output.
The baseline image is pinned to the freshly built complex32 native image
`1dc617de03c2b59633a72573c28fe8745c644a13ae7816f8c1e9769d47f9930d`.
The original verified Mish records supply only the retained native owner
observer; the new permutation oracle is independent stdlib binary encoding and
integer index geometry. Neither Torch nor NumPy is imported or executed.

## Qualification boundary

The suite covers scalar, rank 1/2/4/5/6/64, empty tensors, contiguous and offset
noncontiguous sources, negative axes sent on the native wire, identity axes,
nested permutations, exact addressed-byte mutation, shared Storage/Version,
parent release, surviving writable aliases, live audits and complete refusal
rollback. Existing dtype and float32/float64 autograd outcomes are compared with
the exact previous native image. Complete wire and owner captures are replayed
against a fresh native process.

The original 17-gate whole-PyTorch qualification remains open. This increment
qualifies only the listed storage-view domain. Float8 codes 14..17 are excluded
from this entry even when a later storage successor defines them. Complex32
arithmetic and gradients remain outside this package's claim.

## Recorded result

Both complete clients passed `PASS_STORAGE_PERMUTE_9_THROUGH_13` against the same
fresh native image, SHA-256
`c8f2b92df175943d72e10748433d28336c552e8396d48f85f6425b4317a544f4`
(16,465,920 bytes). The source runtime SHA-256 is
`25ea6ed2e45bbe06feed22e6464be07a136d1b602e84bddf944a73aeafd76ba3`.
The single replacement adds 9 blocks and 68 instructions; it adds no function or
external import.

Per client, all 60 layouts and 420 created permutation views passed. The exact
previous image refused all 70 selected dtype/rank/operation cases with status 7.
All 64 existing dtype cases and 4 float32/float64 autograd cases still succeeded
and matched the predecessor exactly. The 12 refusal categories preserved every
owner byte and its pointer, and the final ownership audit left only descriptor
pages. Forty-one complete ownership snapshots replayed exactly in each run;
all 11,106 matching-client frames and all 8,568 canonical-client frames replayed
byte for byte.

`tests/current96_storage_permute_r47_v1/evidence/RESULTS.json` records the scoped
summary. `STATIC_REVIEW.json` records the whole-function inverse, unchanged
clients, unchanged shared numeric admission and all original limits.
`ARCHIVES.json` indexes every member of four lossless archives: both complete
test outputs, the complete fresh 64-unit cold build, and the initially refused
257-declaration attempt. Every archive was fully decompressed and each member's
size and SHA-256 rechecked before handoff. The initial refusal is retained as
build evidence; the final code preserves the original 256-declaration limit.
