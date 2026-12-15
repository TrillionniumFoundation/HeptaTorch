# True-view construction and complete lifetime replay

The fixed population is all 216 partial-alias/transpose-alias recipes in the original 6,660-case write population, with SHA-256 `bf45d63a6d34a23c38a039164742020b5d5ed6fe6fc02a033305933d7e6a480a`. The full original actual reference is read before selecting these construction states. No outcomes or fixtures are generated from the new native implementation.

Run the producer with unoptimized isolated Python:

```sh
python3 -I -S -B tests/rankn_strided_view_v1/native.py --runtime ABSOLUTE_ELF --build-report ABSOLUTE_PAIRED_BUILD_REPORT --reference ABSOLUTE_ORIGINAL_ACTUAL_WRITE_REFERENCE --output FRESH_NATIVE_DIRECTORY
```

Then run the complete independent readback:

```sh
python3 -I -S -B tests/rankn_strided_view_v1/replay.py --native ORIGINAL_NATIVE_DIRECTORY --runtime ABSOLUTE_ELF --build-report ABSOLUTE_PAIRED_BUILD_REPORT --reference ABSOLUTE_ORIGINAL_ACTUAL_WRITE_REFERENCE --output FRESH_REPLAY_DIRECTORY
```

Both bind the complete source and every product from the two original cold builds before and after. The producer retains complete framed transport and lossless complete Owner bytes. The reader compares every original raw case result, consumes every frame/Owner block, checks the exact original source census, and verifies the final report counts. Construction is compared to actual Torch; subsequent native root-retention, release, mutation and rollback controls are explicitly reported separately. The gate pins the exact 2,326-function image and does not transfer its result to a future combined write/view image.
