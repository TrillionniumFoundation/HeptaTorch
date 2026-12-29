# Independent portable Complex32 cold build

The complete 110-file archive in `runtime/complex32_native_r47` was transferred
with immutable-version and SHA256 checks, then restored in a fresh directory.
The existing portable driver compiled all 64 units and ran the linker once.
All 65 processes exited successfully with complete streams and empty stderr.
The 66.49885649-second build reproduced native SHA256
`83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab`.

`REPORT.json`, `build.json`, `SOURCE_INDEX.json`, `cold-build.stdout` and
`cold-build.stderr` are complete original local records. The image is
16,760,832 bytes; all 14 original limits and all 110 restored files were checked.
The driver enforces a 600-second process wait and 4-GiB POSIX address-space
limit. This is construction evidence; no cgroup qualification, full SOURCE or
native tensor execution is asserted by this build.
