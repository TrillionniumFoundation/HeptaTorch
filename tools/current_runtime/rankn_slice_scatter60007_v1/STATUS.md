# slice_scatter60007 — current source and cold-build status

The current HIA candidate has **2,393 functions** and adds the public CPU Float32 `aten.slice_scatter` operation to the fixed 2,387-function parent. The original SOURCE and its independent **43-object cold build both passed**. Its own public native102 and complete pure replay have now also passed; direct official PyTorch comparison remains pending.

The complete original [source README](README.md), source lock, original reports, and source master remain unchanged. That README describes the original source-only stage; this file records the subsequent cold result without changing its frozen inputs.

## Implementation

The result starts as a new complete copy of the canonical full-storage base. Only the selected slice is overwritten from src. Empty slices leave the copied base unchanged. Src must have exactly the slice's rank and shape; no broadcasting is accepted in this initial implementation. Optional start/end, negative dimensions and bounds, positive step, nonnegative-stride src views, offsets, shared input storage, and zero-stride src are represented through the ordinary public input path.

Both inputs have an independent F32 check before `rankn_select_scatter60006_base_admit`. Extending that shared helper to the separate six-dtype select_scatter candidate does not itself broaden this slice_scatter dtype gate. The separate combined2393 successor now has its own source, cold build and new-image select356/slice102 native-pure results; [its README](../combined_scatter2393_v1/README.md) records the independent identities.

The finite base domain is CPU F32 without autograd, rank 1–64, exact canonical strides, offset zero, full storage, and at most 262,144 elements. Signed stride, address and round-up arithmetic limits remain implementation-domain limits, separate from public argument errors. Output Version and `_is_view()` await direct official observation.

## Exact source and original build

| Item | Complete identity or actual result |
| --- | --- |
| Parent HIA | `17a1ae4f7099c4878c27105e604e8715aa3c6bff`, 7,420,722 bytes |
| Candidate HIA | `7ac3fec4bf85fe420970b1afba351545be4e5c09`, 7,436,579 bytes; SHA256 `943f9cae27d9798a520ec6b5ff8839f921a8d6837a919640f263d4b480982266` |
| HIA change | Six new functions and one root dispatcher replacement; all 2,386 other parent bodies, including every select_scatter60006 body, remain byte-identical |
| Original SOURCE | Exit 0, complete streams; 2,393 functions / 25,343 blocks / 103,316 instructions / 43 units |
| Original typed checker | Exit 0; seven affected bodies, 44 blocks, 233 instructions, maximum ten block parameters |
| Original own cold process | Exec session 89923, terminal exit 0; no reused objects |
| Build products | 43 new objects, 44 compiler/linker processes, 135 complete products |
| New ELF | 9,064,448 bytes; SHA256 `2dbac393a3e338a71e7feaa60002e5e32a03f60720ff57daa5e108de75804d1c` |
| Product execution during cold stage | None; no Torch process ran during that stage |

The ELF Git identity in the original records is computed from its binary bytes. Its actual complete locator is the `own-cold-v1/native/heptatorch` member of the 20-carrier cold archive, not a claimed standalone fetched binary blob.

## Independent root verification

Root independently regenerated the entire candidate with the original composer, compared all generated bodies and the complete inverse, and verified all 39 production sources. The original source archive contains **113 files / 33,322,794 bytes**; every member's complete bytes, mode and original integer physical fields matched.

Root also reconstructed the complete cold archive and read **286 files / 97,036,719 bytes**. The unchanged artifact reader, with its complete reversible 36-to-43-unit adaptation, independently returned exactly the original 135-artifact binding. Source inputs, all builder inputs, source/partition/native process streams, object files and the full ELF remain bound to the original execution. The root checker itself performed no compilation, runtime execution or Torch execution.

- [Original source master](source-evidence/master.json)
- [Original source archive and complete member manifest](source-evidence/complete-members.json)
- [Root complete source review](source-evidence/root-review.json)
- [Original own-cold master](cold-evidence/master.json)
- [Original complete cold members](cold-evidence/complete-members.json)
- [Root complete cold review](cold-evidence/root-review.json)
- [Root cold read-only checker](cold-evidence/root-checker.py)
- [Root actual checker process](cold-evidence/root-processes.json)

## Original image native102 and complete replay

The independent original native session56765 and pure session31497 both completed exit0 with complete streams and empty stderr. They cover37 accepted recipes and14 separate controls, each in two release orders:102 lifecycles,1890 frames,2810 Owner records,1186 snapshots,20162 fields,1588 directed relations and1501 complete native output files. The original1,567-member archive contains5,813,788 bytes. [The complete master](finite-evidence-v1/master.json) preserves all51 gate/source bodies, original process records, reports and lossless carriers. Its earlier archive-reader KeyError and the corrected reader are preserved without altering native/pure records.

This result belongs only to the original7ac3/2dbac393 image. The combined successor has its own102 execution and1,555-member archive even though complete public case rows are byte-identical. Direct official Version/nonview and numeric comparison remain open. Default800/15 and complete-contract counts0/2590,0/688,0/17 remain unchanged.
