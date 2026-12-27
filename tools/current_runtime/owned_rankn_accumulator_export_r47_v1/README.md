# Rank-N accumulator export, opcode 117

This changes exactly two existing HIA bodies, `sd_accumulator_variable` and `sd_accumulator_command`, over the published combined view/F64 source. Both 14-file clients are byte-identical.

The entry uses the existing physical public-handle validator before high-rank refresh. Low-rank and scan inputs retain their original public-view validation. The leaf/history/private-generation suffix and complete command input-admission prefix stay unchanged. The command inlines the original finishing sequence for opcode 117 and uses the existing rank-aware publisher for nonzero nodes. Zero-result errors retain the original publisher.

The typed partition retains 64 modules, 4,444 functions and all fourteen original build limits. The only new module edge is `scan3920v1_27 -> scan3920v1_25`. All original 64 compiler invocations plus the linker succeeded. Only owner27's object changed; the other63 are identical. The actual image is 16,769,024 bytes, below the original 16MiB cap.

## Source reproduction

Run from the repository root, with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/owned_rankn_accumulator_export_r47_v1/materialize.py --output /tmp/heptatorch-accumulator-export-r47
```

The declared source CLI budget is 300 seconds / 2GiB. The adjacent `combined_view_geometry_f64_r47_v1` parent and its frozen ancestors must be present. All52 parent files are pinned. The CLI reconstructs all82 source files and both14-file clients, checks the whole source inverse, exact function edits, typed partition, module edge and original limits. It validates all five actual execution authorities and complete recorded reports without executing a compiler, native image, Torch or network operation.

## Actual original3043

The unchanged original observer/comparator reports **159/3043 matching**, versus **139/3043** for the parent: **20 newly matching, zero matched-to-mismatched**,40 changed observations and3,003 identical. The original execution still exits1 with2,884 mismatches,5,392 differing fields,384 value observations and2,659 error observations.

The separate original collector read17,015 artifacts and480 frozen inputs, verified231,089 complete frames and12,957 full Owner reads, all48 native/replay children clean, full replay equality and descriptor-only state after public release in each batch.

Compressed evidence contains the complete native report, all40 before/after case records, static/cold reports, original65-process record, full readback report, original controls and five actual authorities. Raw wire and Owner files remain at their exact original host paths, pinned in the reports; they are not uploaded in this source package. The offline CLI validates source reconstruction and these recorded results. Full SOURCE admission, full PyTorch compatibility, long qualification and qualification of later compositions remain open.
