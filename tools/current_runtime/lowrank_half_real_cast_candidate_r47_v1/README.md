# Low-rank half real-cast source candidate

This independent candidate applies fifteen whole HIA function replacements and four exact matching-client edits to the frozen public 380a assembly. It preserves the original 82 source files, both complete 14-module clients, all function signatures, 64 units and all 14 build limits. The canonical client is unchanged. Only low-rank F16/BF16 real casts and their bounded owned-node transport are being developed; half views and tracked complex/FP8 conversions remain open.

## Static reconstruction

First run the published parent:

```sh
python3 -I -S -B tools/current_runtime/lowrank_permute_saved_metadata_r47_v1/materialize.py --output /absolute/new/parent380a
python3 -I -S -B apply.py --base-assembly /absolute/new/parent380a/candidate --output /absolute/new/half-candidate
```

The frozen sibling parent `owned_cast_graph_saved_metadata_r47_v1` must also be present. This constructor explicitly relocates all 110 original content identities to that new parent assembly. It does not inherit historical inode or execution identity. It verifies every whole function and client forward/reverse, calls the original typed source checker and writes the complete new source/client tree. No compiler, native executable or PyTorch is executed.

## Actual and pending boundaries

The preceding fourteen-body candidate native 6392c37e3566b26d1705dc6230d2fa68564007d56eae1bdade4ccc8ff168365c actually completed the unchanged selected 318 population: 48 matched, 270 mismatched, 87 value observations, 231 errors and 415 field differences. The three batches preserved 1,831 Owner reads and 63,650 frames with byte-identical replay and six clean native exits. This was actual exit 1; it is not full318 success. The same-dtype half first-gradient version differences disappeared, while 38 value cases still failed graph queries.

The fifteenth body changes only the shared classification predicate for kind64162, rank<=4, dtype5/6; prior F32/F64 and all other classifications remain unchanged. Its operator preparation call returned an MCP timeout and must be reconciled with the original key before retry. No fifteenth-body static/cold/native success is recorded here. This newly portable constructor has also not yet been executed. Successful future static reconstruction does not establish native318, SOURCE admission, or full PyTorch parity.

No root ax_select/lt blocks, Precision F64 low-scatter branch, Cast kind44 descriptor184, or rankn_views_tensor body changes are included.
