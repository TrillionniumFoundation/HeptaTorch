# Training and empty-overlap source join 3478

This module preserves an actual source-only join of complete 3476 and complete 2962 through their entire common 2960 source. The default profile is unchanged and this source result supplies no cold-build or numerical qualification.

## Complete inputs

| Input | Functions | Bytes | SHA256 |
| --- | ---: | ---: | --- |
| Left 3476 | 3476 | 11516068 | 96a9b61753b5e4be6d129b6ae869d6695efb210eb3d8971c935ed5b15e372025 |
| Right 2962 | 2962 | 9805106 | 6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24 |
| Common 2960 | 2960 | 9798409 | 2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6 |
| Original training 3392 | 3392 | 11107213 | e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e |

The complete unchanged 20,757-byte basis-join3470.py supplies the same byte-weaving implementation used for 3470 and 3476. The new producer additionally has an exact 41-stage whole-text inverse to the complete 14,554-byte 3476 producer; that inverse was executed before the source join.

Relative to common 2960, the left branch retains 40 training changes and 516 additions. The right branch changes typed_autograd217_backward and adds leafempty2962_initial and the complete renamed old backward body. Changed and added name intersections are both empty, and the complete shared name set equals common 2960.

The result has 3478 functions, 11,522,765 bytes and SHA256 a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1. Reversing the right delta recovers every byte of left 3476. Reversing the left delta recovers every byte of right 2962. The original function orders and intervening top-level bytes are preserved. A third complete inverse recovers all 11,107,213 bytes of training3392 with exactly nine changed functions and 86 additions.

All 3475 other left bodies, all 2922 other right bodies and all 3383 other 3392 bodies are exact. The 40 training changes and 516 additions remain their original complete bodies. Every replaced left or training body is retained under an explicit full-body alias.

## Actual source checks and shared domains

The original complete parser and SSA checker processed all 3478 functions. The producer checked every call arity, the entire acyclic call graph, all nine original external dependencies and all input bytes/modes/physical identities before and after the operation.

The five overlap-entry closures still reach none of the 40 training-changed functions. The complete new 2962 backward delta does reach these five shared training functions, as does the complete typed closure:

- dtype_original_graph_node_release
- f64ad_node_valid
- tensor_row_release
- typed_descriptor
- typedclone2711_previous_tensor_row_release

All five bodies are the exact original3392 bodies. Their full signatures, calls and complete text are retained. The backward closure is expressly recorded as nonempty; the source pass does not establish arbitrary mixed-runtime equivalence or migrate any parent native acceptance result.

The successful source job is 1a28774c626-774e-43ac, stable key heptatorch-training3476-empty2962-source-c10d-v1, request digest 27ffb01b1903858407298994b9310e985e5f7f9317bb265039a0672b11cbee1c. Its authoritative terminal is exit 0, with the complete 758 stdout bytes, empty stderr and both EOFs.

## Complete evidence

The complete 1,414,012-byte report is preserved in source-admission.json.gz, 256,013 bytes, SHA256 2d0601d8d9600d390df6a1caefd9c7e1ff99d1f8650da4fa9cc8685eab3c1232. All function/call rows and all complete inverse predicates remain in that original report.

The 1,091,624-byte archive has SHA256 249ca3fe3de687996b042fde816aa20e14776b0e3c5d1b60f08e8514250effa6. It preserves 30 complete original files containing 56,976,265 file bytes; its 31 TAR members include the full manifest. The independent preservation job 1a28776de72-774e-43c6 checked every original input, every archived file SHA and mode, the XZ CRC64 and exact EOF. Every transported Git blob was POSTed and GET-read with complete byte equality.

The archive contains all four full source inputs, the original parser/checker, both source producers, exact producer derivation, complete source outputs, five shared bodies and all source-job custody. Git parts and their complete reconstruction map are under validation/typed-overlap-training3478-source-v1.

## CLI and next gate

Run compose.py under Python -I -S -B with --left3476, --right2962, --base2960, --training3392, --basis, --checker, --parser and a fresh canonical --output directory. The basis, parser and checker are included beside the producer and pinned before import.

The exact successful status is PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY. Any new 3478 cold build, linked artifact binding or runtime acceptance must establish its own physical identity and original acceptance populations. Native qualification, full PyTorch rewrite completion and default promotion remain false.
