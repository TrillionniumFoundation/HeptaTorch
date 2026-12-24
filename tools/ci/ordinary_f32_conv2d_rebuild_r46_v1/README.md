# Ordinary F32 Conv2d: source, stored results and cold build

This gate locks all 87 source-package files at commit `c9274e1f20ad153ce5c4fe979efb7186d60641da` in `tools/current_runtime/ordinary_f32_api_conv2d_r46_v1`: 42,533,124 bytes, 61 source shards, 9,703 restored members and 5,763 unique content blobs. It reconstructs the complete current source and all five parent trees, each containing 82 source files and 14 client files.

The runtime contains 4,355 HIA functions in 64 modules, with 24,075 external call relocations. The exact native image is 16,777,216 bytes with SHA-256 `365c5dddb9e12fffd21c59a4c7a5ed1e9ac3bb37ba588dbccde553c6370cd789`. All 14 original resource limits remain fixed.

## Checks

The runner verifies every published member's bytes, Git object identity and mode. It restores the full package and checks every restored member, reconstructs the immediate 4b2f parent and its four complete ancestors, and verifies original function ownership, typed ABIs and module edges.

The original Conv2d comparers are run against their frozen records. The four retained cohorts have 0, 164, 271 and 300 passing cases out of the original 300; the current cohort has 300 Owner records and 300 complete wire replays. The qualifier checks all 7,797 evidence files, 85,971 request frames, 1,456 Owner reads and complete captured Owner snapshots. Original numeric, metadata, signed-zero, lifetime and error rules remain fixed.

The runner performs 64 fresh compilations and one fresh link, checks all 65 products byte for byte, and independently reconstructs the full linker request and its 24,075 relocations. This gate compares existing behavior records and freshly compiles source. It does not execute new native or Torch behavior, promote the default runtime or qualify all of PyTorch.

## Run

Use Linux x86-64, the Python standard library and enabled Python assertions:

```sh
python3 -I -S -B tools/ci/ordinary_f32_conv2d_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 b229023799b7293de4a6ec0a3f46e81109c05ba2ab07247c7c8c2d4b6ab05d6a
```

The workflow uses pinned actions and read-only repository permissions. Its artifact retains the complete restored source, process streams, comparison results, cold objects and executable. `VALIDATION.json` records the completed local run of this exact source lock and gate.
