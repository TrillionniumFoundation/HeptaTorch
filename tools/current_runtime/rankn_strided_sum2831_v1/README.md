# Combined HIA physical-stride gradients and outer sum ordering

This change combines extended rank admission with the exact operand order used
by the fixed CPU reference for Half and BFloat16 reductions. The earlier rank
branch accepted rank 5–64 strided external gradients, while the independent
outer-sum branch corrected NaN sign and payload selection in the 32-column,
8-column and scalar-tail paths. The combined source changes only the rank bound
in the numerical branch and retains the complete old function as an alias.

## Source and native build

| Item | Exact result |
| --- | --- |
| Internal HIA functions | 2,831, including preserved old-body aliases |
| Complete source | 9,255,978 bytes; `b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963` |
| Actual native ELF | 10,674,176 bytes; `adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15` |
| Cold builds | Two independent builds, each 54 units and 55 actual native compiler/linker processes |
| Reproducibility | All 168 source/object/request/tool/ELF artifact pairs compared byte for byte; shared inodes rejected |
| Source ancestry | Complete inverse to outer-sum2830; independent complete inverse to rank2825; complete inverse to common2824 |
| External inputs | All 14 actual build inputs, plus all three outer process streams, checked in each build |

The full-function SSA checker and acyclic call-graph check run over every body.
Both source inverses include every byte outside function bodies. The rank change
preserves the existing geometry, generation, Storage, Version and lifecycle
predicates, and leaves the numerical branch byte identical.

## Actual execution on this ELF

| Population | Cases | Backward calls | Result |
| --- | ---: | ---: | --- |
| Original special-value strided gradients | 48 | 144 | PASS |
| Original finite physical-stride gradients | 72 | 216 | PASS |
| Rank 5/8/32/64 physical-stride gradients | 96 | 288 | PASS |
| Original rank-N zero-axis population | 72 | 216 | PASS |
| Original scalar/inline zero-axis population | 120 | 360 | PASS |
| Original inline direct-view population | 216 | 648 | PASS |
| New rank-N outer NaN interactions | 96 | 288 | PASS |
| Original capacity-boundary population | 40 | 120 | PASS |

The first six groups contain 624 cases, 1,872 backwards, 25,116 frames and 90,696
complete Owner observations. All 19,966 unique Owner capsules were independently
expanded and checked to their full SHA-256, GZIP CRC and EOF. These observations
reference 62,962,489,728 logical bytes. All fixture assertions, including exact
gradient bits, Version, retained old gradient identities, full input storage
canaries, error rollback and final table release, remain unchanged.

The new 96-case interaction population adds rank 5/64, reduction extent 17/65,
tail 17/33/41, physical holes or offset-contiguous input, and both NaN payload and
NaN ordering suites. Its freshly executed fixed-Torch reference and the native
program agree on all bits and lifecycle assertions. The predecessor rank2825
fails after two complete cases: the third case returns `0x7e01` where the fixed
reference requires `0xfe02` in the first 16 logical output locations. The entire
failure, reference and successful replacement run are retained.

Separate actual gates also pass the four exact 262,144/262,145-element capacity
cases and the four live-Saved lifecycle cases plus their original 17 and added
10 negative controls. The capacity rejection checks the entire Owner rollback
and all final tables; it does not accept oversized work silently.

The internal function count is not an operator-coverage count. This increment
does not replace the original complete direct-view96 environment/native/pure
gate or claim the full PyTorch rewrite. Numerical results apply to the exact ELF
above. The fixed finite reference is PyTorch `2.15.0+cpu`, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one compute thread and one
interop thread. Its three loaded binary/Python members are checked before and
after; the independent complete-environment gate has separate evidence.

## Source and preserved originals

`compose.py` and `build.py` are the exact producers used for both cold builds.
`tests/rankn_strided_sum2831_v1/cold_pair.py` binds the complete inputs and invokes
the unchanged original artifact comparison predicates under the explicit
54-unit profile. Every population adapter has an exact full-supervisor inverse;
the fixture and helper bodies are included with the regression sources.

The report directory `reports/rankn_strided_sum2831_v1/` holds the actual source,
cold-pair and 624-case summaries. `reports/rankn_outer_nan96_v1/` holds the fresh
reference, predecessor failure and combined success summaries. Full raw frames,
all Owner capsules, reference bytes, source inputs, compiler/linker products and
terminal streams are in the corresponding Library archives, identified by the
versioned receipts. The archives retain all files and modes with no exclusions.

The cold pair originals are `HeptaTorch_RankStridedSum2831_ColdPair_Originals_v1.zip`
(33,323,721 bytes, SHA-256
`2ddd0924e363d8cc54aa1d80e5ec7996900697dcf44637d03e3296feaa3089cb`).
The 624-case originals are `HeptaTorch_RankStridedSum2831_All624_Native_Originals_v1.zip`
(28,184,102 bytes, SHA-256
`ebffb024ab60eacdd82efbb7b214795e151dc6eb1da5f4df8b606a36e5f4c536`).
Every successful Library create has been followed by full file SHA/ZIP-member
CRC verification and the returned Library ID/version xattr readback.
