# Typed overlapping leaf candidate2954: source increment

The complete HIA candidate is9,773,569 bytes, SHA-256
`9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e`,
with2,954 functions. Its complete2939 predecessor has SHA-256
`74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44`.
This commit records implementation and successful source checks. A completed
native cold build and108-case native pass are not yet recorded here.

## HIA implementation

Five leaf-layout functions acquire an overlapping-layout path. All original
bodies remain as complete aliases; all other2,934 original function bodies are
identical. Inverting the changes restores every original2939 source byte.

The new path supports bounded zero strides and repeated physical addresses,
including storage shorter than the logical element count. It sorts all address
records, accumulates typed counts and incoming values by physical address, then
divides and writes canonical leaf-gradient storage. Existing reverse-axis
zero-stride reduction, clone copying, gradient accumulation, Versions,
public-state checks and object release retain their original implementations.
The physical span selects the BF16 division vector prefix and scalar tail.

The original top-level parser, all2,954 SSA/block checks, call arities and complete
acyclic call graph pass. The nine external dependencies are unchanged. Source
limits are rank1–64, Half/BF16, nonempty logical count up to262,144 and physical
availability up to536,870,912 elements. These limits do not establish numerical
qualification for every accepted input.

## Reproduction

Run with `python -I -S -B`:

```
module/compose.py --parent FROZEN_2939_SOURCE --output NEW_DIRECTORY
restore_source.py --output ANOTHER_NEW_DIRECTORY
```

The composer checks the complete parent and four module inputs, generates the
exact candidate, and runs the unchanged original parser and SSA checker. The
restorer checks every XZ piece, complete compressed bytes, XZ EOF, complete source
SHA and function count. It executes no native code. Original generation scripts
under `generation-provenance` retain local paths as provenance; the portable
entry point is `module/compose.py`.

## Complete108 reference and observer

The fixed-Torch reference at commit
`d286652b601c0df6733c0f25ef4e343929bda3dd` records9 overlapping layouts ×2 dtypes
×2 graph routes ×3 patterns and324 actual backwards. Its whole11,622,737-byte
report is pinned in the observer. All three seed rotations, physical canaries,
observed clone permutations, complete gradient storage, Versions, held-object
identity matrices and gradient clearing remain in the plan. The four original
Owner observer ASTs and complete eight-table cleanup predicates are unchanged.

The complete `native108-source-only/overlap108.py --check-inputs --output NEW_DIR`
passes under `python -I -S -B`. This draft has a zero-length/zero-SHA native pin,
so it cannot accept a predecessor executable. A separately frozen observer must
bind the actual new cold-build identity before native execution.

The original reference attempt's incorrect canonical-clone diagnostic remains
a preserved FAIL in the reference publication. Previous2939 and2937 native
results belong to their respective executables. Full PyTorch acceptance is open.
