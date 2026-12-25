# Shared-UA 4397 Batch and observing-source binding

This package binds the nine-stage SOURCE batch and the observing-source materializer to the complete, sealed shared-UA source authority. It keeps the eight original stages in order and appends `shared-ua-entry`. The original complete stage readers remain in the chain.

## Execution files

- **batch_program**: `continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/batch_source.py` — e0c0cd9acce87d4dd5070616f6aefafe863fa0c9 / 27193 B / 5faa1a3e85f8ca023ed207a2837098a70c84b43c190ce77b65fc17db69efd531
- **batch_input**: `continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/input.json` — 6e3b2bc039ce93ee5eb96e2c17c305e561bb6ff0 / 258400 B / 68fd75d9129d473d6dd678eec714d406deb9dbf3b83867300508ff59470198b1
- **object_input**: `continuation/main64_shared_ua_source_cold_v1/original-object-domain-v1/input-shared-ua-source82.json` — 1da7ac209732c3d77199d0dbe73ee6ce9354fa17 / 21796 B / 2e94816743b5d91302e21ac916ec41d3881a79ca7af7d69444ad758a7a70921a
- **materializer_program**: `continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py` — dd56178caed8d42fdf2858918d969bf0cc885f46 / 37231 B / e90030917aa97cb32028fcc9450e3f81950d59678ab757662ec8aa5e8e9e4cd3
- **materializer_input**: `continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json` — ebd25b152d8a84fb83ba6813eb05807292f5093a / 320122 B / 53bba1e704e4dcaff08a839fb963d5c6b0aacec53bd274b5cedcbda434847148

The original object-domain program remains `c2b739923def92411b07c0c3d008218b975405e5`; this package provides its new fixed input only.

## Interfaces and order

`batch_source.bind(repository, input_path, input_sha256)` returns the original five-slot binding. `run_source(bound, scope, output)` and `read_source(bound, scope, output)` each take three arguments. Its CLI retains `--mode run|read --repository --input --input-sha256 --scope --output` and the required CPython 3.12 isolated no-site process.

The stage order is `remaining`, `parameters`, `pool`, `dropout`, `gather`, `pure-shrink`, `batchnorm`, `closed-round`, `shared-ua-entry`. Their complete SOURCE calls take 13 through 21 positional arguments. The final stage first invokes the complete 20-argument closed-round reader; every earlier stage and physical directory remains available.

`materialize_source.bind(repository, input_path, input_sha256, retained_root)` returns eight slots: repository, old materializer, old binding, batch module, batch binding, original-object module, input, and input fact. Its `run_source` and `read_source` take those eight slots followed by `parent_output` and `output`. This imported module has no new CLI.

The final batch row is index 8. Its physical roots are `scope/shared-ua-entry/source82` and `scope/shared-ua-entry/client14`. The materializer profile is `main64-shared-ua-observing-source-v1`; its original generic report schema and FINAL status contract remain unchanged.

## Retained gates

The original Conv qualification source-state read, independent full batch read, final stage read, both actual `A.check_sources` physical-root checks, complete 82-file source and 14-file client identities, 68 retained inputs, original 14 limits, and complete original-object physical admission remain in the call path. `SOURCE-ADMISSION.json` is retained before the first cold build. Only the fixed builder differs in the new observing source root; the other 81 source files retain their exact identities.

The complete 52-unit original-object comparison yields 23 unchanged original objects and 29 changed original units. The candidate contains 12 new units, so 41 units lack original-object equality. No eligible unchanged original-object gate is omitted. The original object helper and its compiler/linker identities are unchanged. These descriptor results do not infer object bytes or native image size.

The batch still runs under one complete 600-second contextmanager deadline. `SAVED` requires a separate independent batch read before `STOPPED`; all original deadline, permanent-expiration, JSON-list, and stopped-read logic remains. Actual nine-stage elapsed time has not been measured. The later two cold builds retain their original 65-process / 68-product gates and all earlier deadlines.

## Complete source authority

- **program**: `continuation/main64_shared_ua_entry_source_v1/apply_source.py` — 5012e8c603ad20c51630bba4ea1c6d50bce9e1b0 / 43636 B / 5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0
- **input**: `continuation/main64_shared_ua_entry_source_v1/input.json` — 47bbc3de77ce5a6e600480b157fb3cd6ae500159 / 271683 B / f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7
- **derivation**: `continuation/main64_shared_ua_entry_source_v1/complete-source-derivation.json` — 3c3400a31b4bd0d1cb3c33e0d2be01c63c5874b9 / 578514 B / fc97c97cbf148635ab963f1aafd748b47f8ec022c420d4e7749d8a7ac140fb50
- **ready**: `continuation/main64_shared_ua_entry_source_v1/READY-source.json` — e39664da273c8922cd707f7cccf188979a599d0e / 972973 B / 748bbdbbe54f8b16134d608169c3df53acc1ebfd088f0bd669fb7c2d82ea7cc2
- **manifest**: `continuation/main64_shared_ua_entry_source_v1/after/manifest.json` — b61f0fe5573d4a7d4dce4c3be8c2224325e3d4cd / 12655 B / 842ce196cc8998c6583637e393e3d19424eb5d2e4958cef6b3264aedc25cf9c2

The actual source census is 4,397 functions, 44,504 blocks, 207,471 instructions, 64 units, and 24,068 external calls. Each value is read from the corresponding `after_counts` field of the fixed source derivation.

## Derivation and verification

The Batch program has 15 explicit literal edits; the materializer has 21. Complete original and final bodies, whole-file inverse transformations, definition preservation, exact JSON changes, and runtime path additions/removals/replacements are retained in `complete-binding-derivation.json`.

The real SOURCE input names its Python census `python_files`. The binding generator changes exactly one selector from `python_count:SI.python_count` to `python_count:SI.python_files`; the prior generator is retained and the complete inverse is checked. Batch and materializer inputs keep their original output field `python_count`.

The author performed one complete limited binding review: 28,148 deterministic derivation assertions across 22 whole fixed inputs totaling 4,557,800 bytes. It recreated all five output bodies, compared their full identities and bytes, and compared the complete derivation and all 52 object-domain entries with the actual SOURCE derivation. The Batch runtime descriptor census is 848 files / 114 Python / 101,758,006 bytes; the materializer census is 873 / 128 / 103,196,331 bytes. This review did not read those complete runtime bodies or execute their SOURCE pipelines.

Both existing zero-byte `patches/empty.bin` fixtures retain the canonical empty Git blob and SHA256 identities. Runtime descriptor validation accepts those exact empty identities; execution authority bodies remain nonempty.

## Review entry

`continuation/main64_shared_ua_source_cold_v1/binding-v1/replay_review.js` — 49d2daa9c2b124995318fde12503ee114ad5ae6f / 1550 B / 2ab0f048e6718a5102a0426df6ce05b3f5892839382a8843d452681daedef6fc

Use `Function(entryRaw)()(IO, H)`. The entry reads the complete fixed reviewer, review input, and sealed finding, invokes the reviewer once, and compares the complete serialized finding byte for byte. The entry was syntax-checked after the successful author review; the author did not rerun the closed review solely to exercise the wrapper. Root performs the separate independent replay.

## Placement and remaining integration

The READY lists all twelve publication-or-equality files for this package; publish the READY itself as the thirteenth file. Two authoring programs may already exist with these exact identities. The complete materializer runtime is partitioned into four current-package files, 845 shared-SOURCE authority/dependency files, and 24 inherited materializer dependency files. These partitions are complete descriptor mappings, not a fresh branch-path lease. Root must publish or verify the actual shared-SOURCE package and perform the final path/mode lease before activation.

The 68 retained files remain in their original retained checkout. Q, outer preflight/runner, and YAML are separate explicit successors; this package does not modify them. Their authors receive the fixed five execution pins and the original schemas.

No CPython, SOURCE pipeline, cold build, native program, numerical gate, or compatibility gate was executed by this binding package. No existing qualification transfers. This derivation and review did not access Actions APIs, closed job logs, or Actions artifacts, and did not write refs.
