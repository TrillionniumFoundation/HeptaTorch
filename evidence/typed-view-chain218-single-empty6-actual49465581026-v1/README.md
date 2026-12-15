# Actual official six direct-empty-view lifetimes

Original run 49465581026, job 152273064730, produced six complete official reference lifetimes. The archive, original API/log records, all 23 reference files and complete observation lines are pinned here. ROOT decoded the original 1,764,798-byte compact ZIP and reran the unchanged archive receiver. Its entire 118,345-byte verification report is byte-identical to the original.

The compact archive contains 108 tar headers: 83 regular files, 20 directories and five preserved symlink metadata entries. It contains 10,981,434 regular-file bytes. No archived symlink was followed. All 32 source/raw physical facts and four original supervised processes, both streams and terminal states are accounted for.

All six lifetimes succeeded: 84 checkpoints, 258 snapshots, 4,386 fields and 18 successful backward calls. Half and BFloat16 each cover three singleton layouts with one direct empty-view edge. First gradient Version is 1, repeated backward is 2, and recreation is 1; gradient strides are [4,4,2,2,1] and all gradient payload bytes are zero. These are measured records, not hardcoded expected answers.

The receiver preserves the original three reference modules and uses an explicit archive-path adapter. Archived physical metadata is not claimed as the current filesystem identity. ROOT does not rerun Torch. The separate large installed-body artifact remains metadata only here; complete 12,567-body custody is not claimed.

For reproduction decode original-compact.zip.base64, then run verify_complete.py --zip ORIGINAL_ZIP --api original-api.json --output FRESH_DIRECTORY with Python isolated flags -I -S -B. The actual receiver and complete report are linked directly.
