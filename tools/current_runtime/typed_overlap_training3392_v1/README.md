# Typed overlap and training source join 3470

This module produces a source-only candidate. It does not change the default profile, build an ELF, execute Torch or native cases, or transfer a parent qualification.

## Exact parents and common ancestor

The producer reads the complete fixed 2939 and 2954 typed sources and the complete 3324, 3335, 3348, and 3368 training sources. It reconstructs the previously source-only 3392 join from the actual parents and verifies its full 11,107,213-byte SHA256 `e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e`.

The common 2876 source is reconstructed and checked against all 9,389,554 original bytes, SHA256 `66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95`. The original complete binding that provides this identity is `tests/typed_leaf_version2873_v1/binding.py` (Git blob `9bbac932b0d17eec740f3d78a0676ae7e6ac3c8e`).

Relative to that common ancestor, 3392 changes 40 functions and adds 516. The typed 2954 branch changes 9 functions and adds 78. Both changed-name and added-name intersections are empty.

## Complete byte inverses

The producer preserves each parent's original function order and every intervening top-level byte. It weaves added functions at their exact offsets within the shared non-function bytes; it does not reconstruct a parent by sorting function names.

Removing the 78 typed additions and restoring the 9 typed changes directly reproduces the complete source3392 bytes. Removing the 516 training additions and restoring the 40 training changes directly reproduces the complete source2954 bytes. Both inverses compare complete byte strings and record their whole SHA256 identities.

All 3,383 other 3392 function bodies stay byte exact. All 2,914 other 2954 function bodies stay byte exact. Each of the 9 changed 3392 bodies is retained in full under an explicit existing legacy alias. The output has 3,470 functions, 11,491,228 bytes, SHA256 `b3604c4569ac1f2212745d71ccf510d1c459c6a0ae79ef72ffc725615afda6dc`.

The original complete parser and original SSA checker are fixed before import. The producer checks every function, every call arity, the complete acyclic call graph, and the same 9 external ABI dependencies on both parents.

## Actual source-only execution

The independent desktop execution is job `1a28729a6f4-774e-41ae`, stable key `heptatorch-training3392-overlap2954-source-c10d-v1`, request digest `d4bb731223872617d2f958cd87868142afb6bab7bf80e88b7d34c4655bc41a21`. Its full source report has status `PASS_COMPLETE_3392_AND_2954_BYTE_INVERSES_ALL3470_SOURCE_ONLY`. The original stdout is 522 bytes with full EOF; stderr is empty with EOF. The authoritative terminal is preserved separately.

A separate local source-weaving control checks two positive constructions and twelve explicit refusals: common-body conflicts, colliding additions, missing/reordered common functions, literal-byte changes, duplicate functions, omitted/reordered output bodies, extra top-level bytes, call arity errors, and recursion. These are expressly synthetic source controls, with zero native or Torch execution.

## Shared dependencies and next qualification

The full transitive closure of the five overlap entries has no intersection with the 40 training-changed functions. The broader closure of all typed additions and changes reaches five preserved training functions:

- `dtype_original_graph_node_release` and `tensor_row_release` retain the training GC selector and original continuation chain.
- `f64ad_node_valid` first preserves its previous result and otherwise uses the existing training binary-node validator.
- `typed_descriptor` preserves the existing unified Half/BF16 requires-grad constructor behavior; this join does not substitute the older typed constructor.
- `typedclone2711_previous_tensor_row_release` retains the training F64 owner/edge validation and its legacy fallback.

All five complete bodies and call signatures are recorded in the evidence. Their retention is a source fact, not a proof of all mixed-runtime interactions. The report explicitly leaves runtime qualification and preservation of every previously successful runtime path unclaimed.

The next executable gate requires a new 3470 cold build and complete artifact reader, followed by the original 2954 overlap108, the original 2939 layout/empty and inherited populations, and the current-image training3368 original257 plus the 3335/3348 parent populations. Fixtures, references, timeouts, full Owner assertions, and source custody must remain intact. No parent native result qualifies this new image.

## CLI

Run under an isolated, unoptimized Python with `-I -S -B`. Required arguments are `--typed2939`, `--typed2954`, `--common3324`, `--private3335`, `--training3368`, `--f323348`, `--checker`, `--parser`, and a fresh `--output` directory. Every input has a fixed whole-byte pin in the producer; the output directory must not already exist.

The complete source archive also contains all six actual source inputs, both original checking tools, complete outputs, the common2876 and source3392 reconstructions, and the preceding whole-parent audits. It preserves original file bytes and modes and provides a reconstruction map to the original physical input paths.
