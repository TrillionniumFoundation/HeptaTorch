# F32 grad-enabled fill source carrier, r40

This package reconstructs one independently qualified HIA source candidate from an exact predecessor. It implements a bounded F32, rank-at-most-four fill path with native history handling, view masks, shared version updates, zero fill derivatives, Saved failure diagnostics, and multiple-output view provenance.

The portable entry is source-only. The predecessor and candidate in this package are both **35-unit** layouts. The candidate has **3,903 core functions**. This carrier has not been applied to the team's distinct **3,905-function alpha/F64 joint parent** or its subsequent successors. That integration requires an explicit whole-function merge, a legal partition, a fresh native build, and separate qualification.

## Fixed identities

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Predecessor runtime | 12,717,530 | 73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586 |
| Predecessor manifest | 7,725 | a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c |
| Candidate runtime | 12,761,548 | 2d48a69702be460e2de1f7e004e7617fb6107234cf80af476983531d20d4bbca |
| Candidate manifest | 7,794 | e3a6f7f661e8e6a92efdc8dccb27a39bb767da1fc953cc05adad344199a29d75 |
| Separately built native image | 14,680,064 | 9e264b53a9ef21465cb556fe121695119fdbc8d4f05a0d328638f5f9e16fded2 |

The predecessor is the merged35 source represented by the existing merged_peer_source_r39_v1 carrier. The complete source root contains tools/current_runtime/build.py, tools/stack_budget/inspect_stack.py, and the exact runtime, manifest and 35 unit files.

## Apply and reverse

Run with an absolute existing source root and an absent, disjoint output root:

~~~sh
/path/to/python3.12 -I -S -B /path/to/f32_grad_fill_r40_v1/apply.py \
  --basis /path/to/exact_73e0_source \
  --output /path/to/new_fill_source
~~~

The output contains the complete buildable source under tools/ and a source-only report. To reconstruct the exact predecessor:

~~~sh
/path/to/python3.12 -I -S -B /path/to/f32_grad_fill_r40_v1/apply.py \
  --basis /path/to/new_fill_source \
  --output /path/to/new_restored_73e0_source \
  --reverse
~~~

SOURCE_INPUTS.json binds the six executable/carrier inputs. FUNCTIONS.json.gz.b64 contains complete old and new function bodies. LAYOUT.json.gz.b64 contains both exact unit and aggregate layouts, including import headers, declarations and order. Both manifests retain their original bytes. Decompression is bounded and checks the exact decoded bytes and SHA-256.

A real forward invocation reconstructed all 39 files exactly. A separate reverse invocation restored all 39 original files exactly. The delta changes 10 original functions, adds 14 functions, and preserves 3,879 original function bodies. The candidate moves 62 complete existing functions between units. An explicit audit found **zero old unused import declarations removed**. The two support units and both build tools are copied byte for byte.

Four actual refusal controls cover optimized Python, an existing output directory, the wrong predecessor, and a corrupted function carrier. Each source entry exited with its expected rejection; the supervising process verified complete child cleanup and retained the original request, terminal record and streams.

## Native and semantic work represented by this candidate

The native fill path validates admission before changing tensor data. Legal nonleaf fills preserve public tensor identity and update the shared Storage/VersionCounter state. View fills capture the prior base history and a native physical mask. Backward sends an exact zero derivative through written positions and preserves incoming bits outside the mask. The fixed overlapping-view cases retain the actual Torch error and partial-gradient prefix.

The core change uses graph kind 63322. Existing opcode 201 version 1 retains fill action 1 and admission action 2, and adds provenance annotation action 3 and query action 4.

| Protocol or metadata | Meaning |
| --- | --- |
| 60135 | Read the current bounded Saved failure diagnosis |
| Header word 4016 | Non-owning Saved handle recorded at the actual failure |
| Descriptor word 664, low byte 17/19 | Strict F32 multiple-output view provenance |
| Descriptor word 664, bits 8 through 31 | Category 1 Unbind, 2 AsStrided, 3 Unsqueeze, 4 Slice, 5 Transpose |
| Descriptor word 664, high 32 bits | Unbind output index; zero for derived categories |

The Saved query validates the Saved incarnation, original source, Storage and VersionCounter bindings before producing metadata. Its populated response contains 64 bytes: rank, four padded shape words, expected version, current version and operation tag. A successful or partially committed backward resets the prior diagnostic at its start. Atomic refusal follows the existing rollback contract. Repeated reads acquire no tensor or Saved reference, and a released Saved handle produces an empty diagnosis.

The provenance annotation preserves the existing no_grad creation priority and its 9/11 flags. Its metadata does not create history or bump a version. Normal grad-enabled derived views inherit a strict AsStrided category, and the bounded frontend routes assign the more precise names. F64 and complex provenance are outside this added path.

Two independent native builds each executed 35 compilers and one linker under the existing fourteen limits. All 39 core products were byte-identical between the two builds: 35 objects, native image, aggregate runtime, manifest and complete link request. Actual ELF inspection counted 32,760 external call relocations against the unchanged 32,768 capacity, leaving eight. The first outer cold report accidentally displayed headroom zero; that original report is preserved. The second report records the corrected arithmetic and the unchanged actual products.

The separate finite observations include the original 96 fill cases and an independently frozen 12-case Unbind rejection/provenance population. All 108 semantic observations, 108 lifecycle checks and full saved-frame replays matched. A further 54 protocol controls passed in two native sessions, with 357 frames and 446 commands and identical saved-frame replay. These are bounded observations on the image above. The source-only apply operation does not transfer them to any rebuilt, merged, or differently bound candidate.

A separately frozen 16-case normal-Unbind AD population was executed against both the prior v7 baseline and this v10 candidate. Both runs failed all 16 semantic comparisons: the leaf gradient version was 1 after the first backward and 2 after the second, while the actual Torch reference recorded 0 and 1. The two native runs' complete observations and difference records were byte-identical; every other observed field matched the reference. All 16 lifecycle checks and full saved-frame replays passed in each run. The original reference, both failed observations and both failed comparison reports are retained. These results identify an existing native gradient-construction version gap; they do not qualify normal Unbind AD or a general frontend integration. A subsequent provenance-scoped repair requires its own source candidate and fresh qualification, without changing this carrier or its recorded failures. Native response-capacity refusal was reviewed in source but is not among the 54 executed protocol controls.

## Scope and remaining gates

The recorded reference installation is Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with fixed AVX2 dispatch and one thread. The reference wrapper re-read all 12,567 installed members, totaling 751,277,549 bytes, before and after capture. The separately audited upstream source pin is 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. These pins have distinct meanings.

Production oracle qualification remains false. The historical installation/receipt gates remain open, and all 17 global HOLD gates remain open. This package does not establish full PyTorch parity or completion of a full HIA rewrite. Earlier failed candidates, original observations and original failed receipts are retained separately.
