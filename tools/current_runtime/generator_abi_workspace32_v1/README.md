# Original Generator131 ABI linkers: disjoint image16 relocation bitmap

This successor retains the original runtime and legacy session ABI linkers. It
does not substitute the production entropy session linker for the runtime tool.
The fixed Generator131 gate still requires all 24 oracle, 11 native, 59 entry,
and 37 dispatch cases, followed by its independent replay.

## Observed boundary

The actual common2662 Generator131 attempt ended with exit 1. Its entry59 worker
compiled the original probe successfully, then the original runtime linker
`83b9bbed407dcdc1812c3293bbfacc6748f09b556a8203e4d19b61554b3c1539`
returned exit 2 with empty stdout and stderr on the complete 52-object request.
The request was 12,967,069 bytes, SHA256
`9972f53d3252c7b005d284f6b7ce3553c4b7979e182fcf4273cc9dd516d6d8c4`.
The original compiler and probe source were unchanged. None of the 59 entry
cases completed in that attempt; no failing record is reclassified here.

The previous ABI image16 producer had already enlarged its request bound to
32 MiB and its application image bound to 16 MiB. It left the original bitmap
at `[3 MiB, 11 MiB)` and retained a 16 MiB tool workspace. The separately
qualified production session image16 source explicitly relocates its bitmap to
`[16 MiB, 32 MiB)` to avoid the inherited module/stack metadata. That source
observation identifies a concrete layout risk. It does not by itself establish
which branch returned the earlier native exit 2.

## Complete source preservation

`basis/` contains the two complete, fixed previous producers. `build.py` derives
the previous ten-process cold builder with a full counted byte inverse. Every
original process, actual executable observation, request, stdout/stderr, EOF,
timeout, original executable reproduction and unchanged-input check remains.
The original bootstrap prefix is reproduced with its original 16 MiB workspace.
Only the newly emitted tool filter receives the 32 MiB workspace.

`source.py` first executes the exact four-instruction image16 derivation. It
then changes five additional integer constants: the minimum tool workspace,
the bitmap initialization base and extent, and its two read/write bases. The
whole source inverse recovers both the failed image16 predecessor and the
original 44-function source. Exactly f0, f1 and f5 differ from the original;
the other 41 functions, including application startup, remain byte-identical.
All original object, module, stack, relocation, entry and ABI predicates remain.

The new bitmap occupies `[16 MiB, 32 MiB)` and is disjoint from the inherited
workspace interval `[0, 16 MiB)`. Image capacity stays at 16 MiB, input capacity
at 32 MiB and application stack capacity at 8 MiB.

## Reproduce the native discovery builds

The original 25-file fixed stack input archive and the exact Hepta checkout
`f33d8da316de8fdf27b504371f1a5310997ff548` must be available. The existing
builder verifies every original input byte; paths are ordinary separate copies.
Each output directory must be new.

```sh
python3 -I -S -B build.py \
  --upstream /absolute/fixed-Hepta \
  --stack-build /absolute/fixed-stack/stack \
  --support-root /absolute/fixed-stack/repo \
  --output /absolute/fresh-workspace32-cold-a
python3 -I -S -B build.py \
  --upstream /absolute/fixed-Hepta \
  --stack-build /absolute/fixed-stack/stack \
  --support-root /absolute/fixed-stack/repo \
  --output /absolute/fresh-workspace32-cold-b
```

These are explicitly unpinned discovery builds. The source package and its
local producer-inverse proof do not claim native execution, original59 or
original131 qualification, numerical acceptance, default promotion or a
complete PyTorch rewrite. The next steps are two actual cold builds and their
complete byte comparison, a new independent tool identity, the original fixed
52-object request, and the unabridged original131 gate and pure replay.

The prior common2662 attempt, all raw tool streams and the failed request remain
separate immutable evidence. Later success must use a new output directory and
explicit source/tool pins.
