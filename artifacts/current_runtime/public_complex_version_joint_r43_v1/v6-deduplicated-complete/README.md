# Complete public API raw records

This directory delivers every member of the original API qualification archive through content deduplication. The three parts reconstruct a 25,671,372-byte XZ bundle, SHA256 `b185947e2e02d6b528d3e8803cca66e7fa2ebd63d3458f11a1a5fd0bfc3d16c1`.

From this directory, concatenate the parts in the order recorded by `INDEX.json`:

```sh
cat evidence.tar.xz.part-0001 evidence.tar.xz.part-0002 evidence.tar.xz.part-0003 > evidence.tar.xz
python3 -I -S -B RESTORE.py --archive "$(pwd)/evidence.tar.xz" --output /absolute/fresh/parent/restored-api-records
```

Choose an existing parent directory and a destination that does not exist. Verify the part and whole-bundle sizes and SHA256 values against `INDEX.json` before restoring. The restorer accepts regular payload members, validates the complete payload population, checks every payload hash and size, creates every original file, and restores original file and directory modes. The producer also reopened the original archive, compared every selected file to its payload, ran the restorer, and compared every restored file byte and mode. `VERIFICATION.json` and `restore.stdout` record that execution.

There are 18,657 original payload files, plus the original embedded `META/ARCHIVE-MANIFEST.json`, for 18,658 restored files, 3,411 directories and 945,452,349 bytes. Repeated payloads are stored once and reconstructed at every original pathname. `MANIFEST.json.gz` is a lossless transport of the complete manifest embedded in the bundle. `ORIGINAL_INDEX.json` and the restored META records retain the original population and dependency declarations. External build or reference dependencies declared by those records remain external.

The original complete archive remains preserved on the producer host. This derivative includes all of its selected members, including failures, raw streams, controllers and source records. It changes no runtime image, fixture, expected result or qualification outcome. The subsequent root review is `tools/current_runtime/public_complex_version_joint_r43_v1/RAW_DELIVERY.json`.
