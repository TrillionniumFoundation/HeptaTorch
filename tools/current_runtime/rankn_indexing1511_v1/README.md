# Common rank-N indexing profile: 1,511 native HIA functions

This isolated source combines the frozen 1,498-function view runtime, seven
gather functions (opcode 162), and six fill functions (opcode 163). Opcode 161
continues to provide singleton-axis views. Opcode 155 and every older route
retain their inherited identities. This profile does not change canonical800
or the existing standalone profiles.

The composer proves two complete byte inverses. Relative to gather1505, only
the outer `command` body changes and all other 1,504 bodies remain identical.
Relative to fill1504, only `rankn_fill_previous_command` changes and all other
1,503 bodies remain identical. Five operational fill bodies are copied exactly;
the fill predecessor wraps the entire gather dispatcher. No runtime tensor
operation falls back to Python or Torch.

## Frozen source and cold build

| Artifact | SHA-256 |
| --- | --- |
| Aggregate: 4,844,771 bytes / 1,511 functions | `1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459` |
| Native ELF: 6,221,824 bytes | `5d151d2d1c93ff5f8055dc25f52b94afa9fb7924ecbf6b58284bd58d3faa9389` |
| Manifest | `51a7a6d4899b55cff609f587161ad073008d44687ccecb2c252e9f17bdbd9278` |
| Composer | `9f6ad0379373268944372604776c37248eb110777643d4824709e8fde0f808b2` |
| Original cold-build report | `f7f3b35478f6fcda829143c132d1d89a8e8aa07f0fdd47dd0698dd44f27d0671` |

The actual partition has **29 objects and 30 compiler/linker processes**. All
were built afresh, with complete process streams and exact toolchain identities.
The common strict binder is `tests/rankn_indexing1511/build_binding.py`.

The complete original cold record has been saved and checked member by member:
138 files, 47,586,903 uncompressed bytes, compressed into 8,825,351 bytes with SHA
`dbe423de41ec0fb699ec81eb7d17b6cced85a7b725d3d0119d22c8dd03414349`.
The archive is an external durable checkpoint, not yet a Git evidence bundle.

## Runtime qualification remains separate

This source/cold-build checkpoint does not inherit gather1505, fill1504 or
shape-view1498 runtime qualification. The same-image ordinary suite is being
prepared for all 4,710 gather cases, all 168 fill cases and the 136,966 successful
calls from the fixed shape-view reference. The 22,632 reference-error records
remain part of reference auditing and are not executed by that ordinary suite.
Until those common-image records complete, `runtime_qualified` remains false.

The proposed suite contains no old resource or exceptional-input experiments.
It uses explicit new common-image binding and ordinary retained-root lifetimes.
Frozen standalone producers and profiles remain unchanged.
