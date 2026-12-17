# Typed direct-view rank and lifetime fixes (2812 and 2813)

Two native changes extend the fixed CPU Half/BFloat16 direct-view path and correct its release order. The `2813` label is an internal function population, not an operator coverage measure.

## Implementation

The 2812 composer raises only the selected single-zero-axis rank predicates from 4 to 64. It retains both original function bodies and checks the entire 2810 parent, every unchanged function and nonfunction byte, all SSA/block arities and the acyclic native call graph. Its actual 72-case run exposed a separate release failure after correct backward values; that failure remains published.

The 2813 composer changes only `dtype_original_graph_node_release`. Live typed direct views select the existing ordered release, which releases the Tensor row before decrementing the parent edges. Previously, an unretained direct view could decrement its base's edge count while the view was still live. The unchanged full view/census validator then correctly rejected the transient inconsistency with error 9. The old release body remains available verbatim under `viewrelease2812_previous_graph_node_release`. Other node dispatches, family 217/220 handling, validators and numerical kernels remain byte-identical.

## Actual cold build and regression

The cold build produced 54 objects with 55 native compiler/linker processes and no object reuse. All processes completed; the ELF is 10,588,160 bytes, SHA-256 `f0a7cc9f4921041d8cd15e7a85d9d04bc8af221ac6051a34b73cebb4210fec83`. The complete HIA source is 9,176,370 bytes, SHA-256 `35c5a04b8fa46cdb5536ce89c092a426b11410713fe3a7e74a0aa5cfefdcab46`.

| Actual population | Cases | Backward commands | Protocol frames | Full Owner observations |
| --- | ---: | ---: | ---: | ---: |
| Rank 5/64, zero-axis position/extent, depth, retention and clearing | 72 | 216 | 3,024 | 10,872 |
| Cancellation and zero-axis numerical stress | 120 | 360 | 3,840 | 13,080 |
| Direct/strided view, clone, backward and lifetime regression | 216 | 648 | 8,964 | 32,400 |
| Total | 408 | 1,224 | 15,828 | 56,352 |

All three original fixture bodies ran unchanged against the new ELF. Each case completed three actual opcode-60025 backward commands with success value 1. Complete original Owner frames, version/retention/lifetime assertions and final releases passed. The full artifact reader, whole source inverse, cold artifact census and every captured source input were checked before and after each population. All three native child processes returned 0, with both output streams at EOF and empty stderr. These runs used the previously executed complete fixed-Torch reference bytes; the regression runner did not rerun Torch or claim the full private-environment gate.

## Reproduction and original artifacts

`tools/current_runtime/rankn_zero2810_v1` derives exact2812 from exact2810. `tools/current_runtime/typed_view_release2812_v1` derives exact2813 from exact2812. Each composer pins its entire parent. The three exact supervisors are under `tests/typed_view_release2812_v1`; the full original rank72 fixture and its 120-case derivation are under `tests/typed_view_rankn_zero72_v1`. The archived support census includes the actual compiler, linker and complete cold-build inputs. Paths in original process requests record the executed locations; move originals only through a reader that verifies the entire archive and its manifest.

The Library receipt in this directory identifies `HeptaTorch_ViewRelease2813_Cold_And408_Native_Originals_v2.zip`. It contains all 13,686 frozen files (186,608,959 source bytes), all 14,582 paths, their modes and complete raw observations, without exclusions. Every archive member and the complete ZIP were read through CRC/EOF and matched to the original file hashes; Library attributes and the whole local SHA-256 were checked after upload. The 39,106,198,656 logical Owner bytes are repeated complete observations, not the compressed archive size.

## Remaining gates

The independent large-reduction 40-case population exposed a separate existing 4,096-element clone-domain limit; its fresh Torch reference completed, while native execution stopped at a 7,967-element clone before backward. It is not included in the 408 passing cases. Larger storage/gradient capacities and genuine live Saved-owner paths are being checked separately. The full fresh-private-environment 96-case gate and its final pure-reader join remain independently tracked. These changes cover the identified direct-view rank/lifetime behavior; the full PyTorch rewrite remains open.

The earlier cloud2813-v1 attempt lost its executor before a terminal result could be collected. The retained observation labels it unknown, and this report relies exclusively on the complete v2 cold build and actual native runs.
