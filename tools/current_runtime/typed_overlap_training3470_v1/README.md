# Training and view-bounds source join 3476

This module records an actual source-only join of the complete 3470 training candidate and complete 2960 view-bounds source. The default profile is unchanged. No new compiler, ELF, Torch or native execution is part of this result.

## Exact sources and complete inverses

| Input | Functions | Bytes | SHA256 |
| --- | ---: | ---: | --- |
| Left 3470 | 3470 | 11491228 | b3604c4569ac1f2212745d71ccf510d1c459c6a0ae79ef72ffc725615afda6dc |
| Right 2960 | 2960 | 9798409 | 2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6 |
| Common 2954 | 2954 | 9773569 | 9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e |
| Original training 3392 | 3392 | 11107213 | e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e |

The complete 20,757-byte published 3470 producer is retained unchanged as basis-join3470.py. Its original join_sources function weaves function additions into the original intervening top-level bytes. It does not sort or regenerate a parent's source.

Relative to common 2954, the left source has 40 changed functions and 516 additions. The right source changes leafov1_admit, leafov1_extent, leafov1_normalize and leafov1_scatter_seed and adds six functions. Both changed-name and added-name intersections are empty. The exact source-name intersection equals all 2954 common definitions.

The result has 3476 functions and 11,516,068 bytes, SHA256 96a9b61753b5e4be6d129b6ae869d6695efb210eb3d8971c935ed5b15e372025. Complete reverse transformations reproduce every byte of left 3470 and right 2960, including each parent's function order and top-level bytes. An additional direct reverse transformation reproduces the entire original 3392 source, with exactly nine changed functions and 84 additions.

All 3466 other 3470 bodies, all 2920 other 2960 bodies and all 3383 other 3392 bodies remain exact. All 40 training changes and 516 additions retain their existing body bytes. The four replaced 3470 bodies and nine replaced 3392 bodies are retained in full under existing explicit aliases.

The original complete parser and original SSA checker were fixed before import. The actual producer checked all 3476 functions, 39204 complete call arities, the entire acyclic call graph and the same nine external dependencies on every full parent. Input bytes, modes and physical identities were reread unchanged.

## Shared dependency boundary

The transitive closure of the five overlap entries reaches none of the 40 training-changed functions. The complete new 2960 delta closure also reaches none. The broader closure of all typed additions and changes reaches exactly these preserved training functions:

- dtype_original_graph_node_release
- f64ad_node_valid
- tensor_row_release
- typed_descriptor
- typedclone2711_previous_tensor_row_release

Their full original bodies, signatures and calls are retained in the evidence. This source result does not prove all mixed-runtime interactions or settle current numerical blockers, including empty-view behavior. A future image requires its own complete cold binding and the original training and typed acceptance populations. No parent native result qualifies this candidate.

## Actual execution and original launch history

The successful source-only execution is job 1a28766a4f0-774e-432b, stable key heptatorch-training3470-overlap2960-source-c10d-v2, request digest 293c9c47bd26c7ee0685f203df29bf2f2866efb3e7d0b1409f94f13f813031cd. Its authoritative terminal is exit 0, with all 615 stdout bytes, empty stderr and both EOFs.

The earlier launch 1a287651a02-774e-431e remained historically UNKNOWN. The official exact-digest fence prevented a future launch under that identity before the independent v2 execution. Its original request, failure observation and fence are preserved without inventing a terminal result.

## Complete originals

The complete 1,393,340-byte report is retained as source-admission.json.gz (253,473 bytes), with every function and call row. The archive preserves 30 complete original files, 56,823,272 uncompressed file bytes, including all four source inputs, original checking tools, producer, full outputs, five shared bodies and execution custody. Its 31 TAR members include the embedded complete manifest.

Archive SHA256 eb507350a5185be6487bf077b3a2b9696f988684c001659954bfc00ade37d59c covers all 1,085,612 bytes. The separate preservation job 1a2876cd837-774e-4351 reread every member SHA and mode, the complete XZ CRC64 and EOF, and every unchanged original input. Ordinary Git blob POST and GET then compared every transported byte. The exact two archive parts and reconstruction map are under validation/typed-overlap-training3476-source-v1.

## CLI

Use an isolated, unoptimized Python with -I -S -B. Required arguments are --left3470, --right2960, --base2954, --training3392, --basis, --checker, --parser and --output. The basis, checker and parser files are included beside compose.py. All inputs are fixed by complete byte count and SHA256 before loading; the output must be a fresh canonical directory.

The successful source status is PASS_COMPLETE_3470_AND_2960_AND_3392_BYTE_INVERSES_ALL3476_SOURCE_ONLY. Runtime qualification, full PyTorch rewrite completeness and default promotion remain false.
