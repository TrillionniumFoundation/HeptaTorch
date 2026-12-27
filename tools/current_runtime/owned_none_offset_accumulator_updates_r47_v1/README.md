# None-offset accumulator updates on the c9b composition

This package reconstructs the exact c9b + D + E source endpoint measured as native `7459d45156d3c81db45b582f1b0c6c1db261d7b15cf05446be3bd86f2b83994e`. It depends on the published 329-file `owned_none_offset_accumulator_export_r47_v1` namespace and that parent's declared ancestors. Parent package files are not copied into this namespace.

D changes `sd_accumulator_command` to reuse an existing public handle. E changes `native_f32_nograd_fill_admit_v1` and adds its one exact import for the recorded F64 cast no_grad-fill case. The two complete function changes commute. The original composer verifies both orders, full inverse source maps, and the complete E-to-composed-source projection. All 28 client files are identical to c9b.

## Run the declared source-only entry

From a repository containing this namespace and its published parents:

```sh
python3 -I -S -B tools/current_runtime/owned_none_offset_accumulator_updates_r47_v1/materialize.py --output /tmp/heptatorch-none117-de-source
```

The output directory must be new. The declared execution budget is 300 seconds and 2 GiB. The entry materializes 82 source files and both 14-file clients, executes the unchanged full composition and inherited constant proofs, checks all 64 typed units and the 14 original limits, replays the frozen 58-case and raw144/raw54 comparisons, and verifies complete recorded static/cold/native authorities. It does not execute a compiler, native image, Torch, full3043 reference comparison, or external raw Owner/object trees.

## Actual evidence and limits

The original 64 compiler processes and one linker exited 0 on this endpoint. The image is 16,769,024 bytes, leaving 8,192 bytes under the unchanged 16,777,216-byte limit. Only `resize_inplace_storage_v1` and `scan3920v1_27` objects differ from c9b; the other 62 objects are byte-identical.

The frozen matching-client saved-parameter suite passed 58/58, with raw144/144 and raw54/54, 3,440 replayed frames and 572 complete Owner snapshots.

The original 3,043-case matching-client suite remains partial: **175 matched and 2,868 mismatched**, with 5,302 differing fields, 384 values and 2,659 errors. Its process correctly exits 1. Relative to c9b, exactly 16 cases newly match, no previously matched case regresses, and 3,027 observations are identical. All 3,043 observations are identical to the independently measured E parent. The original collector reread all 17,015 artifacts and 1,297 inputs, replayed 239,635 frames, decoded 12,957 complete Owner snapshots, and verified all 48 child processes exited cleanly.

The first static controller's incorrect external-call expectation of 25,050 is preserved with its complete failure records and inverse correction to 25,051. Product source did not change in that correction. All earlier c9b failures remain with the parent package.

This is an explicit candidate package. It does not change the default `cast-int64-r48` development profile. No complete common-ancestor proof between the default 38d0806b endpoint and this composition is claimed here. Full SOURCE admission, canonical native qualification, and full PyTorch compatibility remain open.
