# Independent retained intermediate gradients on caff1270

The candidate is `bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c`, with 1,271 functions. Its exact parent is `caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b`. The complete parent bytes are retained at `source-v1/complete-parent.hepta`.

## Actual source change

Only `native_targeted_grad_cone` and `native_targeted_grad_execute` change. The sole new function is `native_targeted_grad_retained_apply`. All 1,268 other complete parent bodies remain byte-for-byte identical, including every retained gradient allocation, accumulation, layout, gradient binding, cleanup, Saved check, error eligibility and reply function.

The cone accepts valid retained flags 0 and 1 within the existing F32 domain. It continues to reject malformed flags. Execution calls the new wrapper at the original retained hook position, before the same node's Saved check. Target stopping and propagation routes remain unchanged.

The wrapper calls the original `retained_apply`. It records a prefix effect only after success, zero errno, and a real `gradient_binding` equal to the previously reserved fresh descriptor and different from the previous binding. It does not invent a gradient or set a Version counter. The existing context word at offset 80 can consequently represent either a real Saved consumption or a verified retained gradient replacement.

## Error boundary

The caff parent limits semantic exception commits to its original valid single 96-byte opcode 142 request, retain_graph=False, real check_node error 6 or 10, successful cleanup, and verified prefix effects. The owners support, step implementation, error guards, private reply marker and ordinary rollback remain unchanged.

This layer does not claim that retain_graph=True Saved exceptions preserve retained hook effects outside that boundary. The original 50 retained cases contain four rounds each; their exceptional retained outcomes are in the final retain_graph=False round. Any broader exception ordering domain needs separate reference and execution evidence.

## Fixed observation domain

The unchanged reference is the original 250 cases and 1,000 rounds:

- reference path: `B/targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl`;
- complete SHA-256: `820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da`;
- the 50 cases with role `retained-intermediate` call retain_grad on a real nonleaf. They are distinct from the retain_graph argument;
- original successful outputs, raw F32 words, Tensor layouts, result aliases, held first results, input/seed observations and Saved exceptions remain unchanged.

V11 adds the original reference's before/after public gradient logical values and object identity comparisons. Only the explicitly retained nonleaf is removed from the old no-write guard. Leaf x/w .grad binding, full descriptor, Storage, Version and entire data are still compared in the actual HIA trial before any modeled rollback.

The original observation boundary remains explicit: logical shape, strides, offset, version, dtype, requires_grad and all F32 words are directly compared; is_view, base_is_none, is_leaf, storage_bytes and physical_hex are not newly claimed as direct reference comparisons. Complete request, response and before/trial/committed Owner bytes are retained per frame.

## Actual verification at this snapshot

- SOURCE job `1a2665a67ed-10ced-a35f`: actual exit 0, complete stdout 7,039 bytes, stderr 0. Full inverse, original parser, global SSA, maximum 16 parameters, 25 physical partitions, and 12 source identity mutations / 24 refusals pass. The latter are source identity controls, not runtime semantic tests.
- Compiler-only job `1a26668684b-10ced-a4c5`: actual exit 0, complete stdout 2,783 bytes, stderr 0. All 25 original physical units compile under the fixed compiler, with the original 120-second per-unit and 3,600-second outer bounds. No linker or generated runtime is executed.
- V11 full model job `1a26665b1b4-10ced-a48c` is running at this snapshot. This document assigns it no terminal credit.
- Parent model/native success is not transferred to this candidate. No new cold build or native qualification has run.

The first source attempt `a32d` failed the exact Python 3.12 guard before producing a candidate. The model-source preparation launch `a464` has a preserved historical unknown outcome and a confirmed future-launch fence; it was not replayed. A new preparation v2 in its own output directory passed at `a484`. All original raw CallToolResult text is retained without reserializing integer request fingerprints.
