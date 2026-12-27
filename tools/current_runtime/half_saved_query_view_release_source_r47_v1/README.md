# Half saved-query and view-release source projection

This package reconstructs the source endpoint recorded as 0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770. Supply the complete output of the published `typed_half_leaf_accumulategrad_source_r47_v1/materialize.py` entry. Every one of its 82 source files and two sets of 14 client files must match the frozen 0d7 content identity. Only explicit index locators may differ.

```bash
python3 -I -S -B tools/current_runtime/half_saved_query_view_release_source_r47_v1/materialize.py --base-assembly /absolute/ci16/candidate --base-index /absolute/ci16/STATIC_SOURCE_INDEX.json --output /absolute/fresh/source17
```

The new source stage is declared at 180 seconds and 2 GiB. Its caller must enforce and observe those resources. This entry does not create a cgroup itself, compile HIA, run a native image, run Torch, or inherit any historical execution result.

## Source changes and checks

The final source changes two existing functions: `typedview2765_view_structure` accepts only a fully validated named saved-axes hold for the supported half views, and `native_f32_owned_graph_query_r46_v1` reads the corresponding saved metadata. The query's final SSA projection removes eight declared names while preserving the complete branch expressions, edge arguments and ordered 195 calls. It reaches the original compiler's highest-slot limit 2047. The original builder and all 14 limits remain unchanged.

The entry checks the aggregate's 4,453 definitions and all 4,481 definition instances across 64 units with the fixed published SSA checker and an independent declaration lexer, including every result in a multi-result declaration. The source-only counts are 4,453 functions, 44,667 blocks, 211,142 instructions and 25,254 external calls.

Both original source models still execute. All 177 view controls pass; 165 expected-zero results include the original implementation's two rejections of valid actual state. The query model retains its 201 constructed controls, 132 original F32/F64 comparisons and complete saved-hold reader controls. It executes on the frozen intermediate query; complete final SSA expression, edge and call equivalence establishes the final projection.

## Explicit failed-history reconstruction

The earlier 5c2 source passed its source gate but its cold compiler refused scan27. Its 2,056 declared names produce highest slot 2055. That failed cold remains a failure.

Portable execution rebuilds every one of the failed endpoint's 110 files from the valid parent and the original exact view/query edits, then checks each recorded bytes/SHA identity. It retains the original failed index and build record unchanged. `VIRTUAL_FAILED_INPUTS.json` records all 110 historical paths, exact identities and reconstructed physical files, plus the copied failed build record. `REPORT.all_inputs` contains actual readable physical paths only. No ai395 directory or network connection is required.

The output includes complete valid-parent and failed5c2-to-final 110-file inverses, both application-order proofs, original64/14 checks, native SSA proof, models, source index, report and handoff. `PORTABLE_INDEX_BINDING.json` records both full index projections; original recorded indexes are never rewritten. No client bytes change.

`APPLY_SOURCE.original.py` and `APPLY_SOURCE.py` retain the original successful local controller. `PORTABLE_ENTRY_INVERSE.json` records every explicit portability edit and reconstructs that controller byte for byte. Historical operator controls and their original inverses are retained as records; the public command is `materialize.py`.

The actual local V2 source gate passed under observed 180-second/2-GiB limits. This package does not claim a new cold build, native318 result, full SOURCE admission, or GitHub Actions execution. Those are separate recorded qualifications.
