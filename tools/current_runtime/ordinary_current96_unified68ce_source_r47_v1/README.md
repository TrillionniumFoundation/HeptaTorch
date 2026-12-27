# Frozen unified68ce source overlay

This package reconstructs the complete frozen 68ce source82 and the canonical and matching memory-format-v2 client14 trees from the previously published complex32/float8 0387 assembly.

Run the published base assembler first, then:
```sh
python3 -I -S -B tools/current_runtime/ordinary_current96_unified68ce_source_r47_v1/apply.py --base-assembly /absolute/base0387 --output /absolute/unified68ce
```

The output has source82/, client14/ (matching), canonical-client14/, ASSEMBLED_FILES.json and REPORT.json. The 110 source and client files must match the frozen index exactly. No compiler, linker, native runtime, Torch subprocess or network is executed.

The entry retains the original builder, all 64 unit checks, all 14 limits, global and owner ABI checks, import/DAG checks, complete whole-file forward and reverse transformations, and the three original structural rejection controls. Sixty existing functions change, sixteen functions are added, eight definitions move owners, and no function is removed. Twenty-three source files and five of the 28 client files change. The complete inverses and effects use the byte-identical published strict zlib/base64 decoder.

Recorded summaries describe the original 64 compilations plus one link, both 35-case/263-check live-dtype runs, and both 144-case iteration runs with all 9,695 original frames freshly replayed. This lean entry only verifies their pinned summary custody. It does not replay those raw records, rerun native tests, or claim a new cold build. Complete original records, failures, actual authorities and control inverses remain in the separate preserved full archive identified in PATCH.json and history/FULL_ARCHIVE_HANDOFF.json.

Scope remains finite: SOURCE admission is null; long-main performance and high-rank cast autograd are OPEN. The frozen 68ce retained-chain population is 0/48 for each client. Later successful 2604 results are not inherited. Same-image 3918 and final-six results are not part of this frozen summary and can be added through a separate evidence increment.

All source/client bytes are losslessly included in the inverse payloads or required from the exact published base assembly. The large historical evidence bundles are not copied into this namespace.
