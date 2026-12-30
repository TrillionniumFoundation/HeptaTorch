# Current R54 HIA source package

This package restores the exact current 110-file source composition and builds its native image using the existing HIA compiler, linker and unchanged cold builder.

## Restore source

Use Python 3.12 or newer, with assertions enabled. From the repository root:

```sh
make r54-source HT_R54_OUTPUT=/tmp/heptatorch-r54-source
```

The equivalent direct command is:

```sh
python3 -I -S -B tools/current_runtime/r54.py --output /tmp/heptatorch-r54-source --source-only
```

The output must be a fresh path outside this package. The restored tree is under `candidate/`, with `source82/`, `client14/` and `canonical-client14/`. The entry checks every member twice through the unchanged original loader and records `REPORT.json` and `R54_ENTRY.json`.

## Build the native image

Native builds use the existing Linux toolchain restoration path:

```sh
make r54-native HT_R54_OUTPUT=/tmp/heptatorch-r54-native
```

The direct entry also accepts `--compiler PATH --linker PATH` together. The native image is written to `native/heptatorch`. The original 64 compile children, one link child, fourteen limits and 16 MiB image limit are preserved. The expected image is 16,773,120 bytes, leaving 4,096 bytes below that cap.

## Exact contents

| Item | Identity |
| --- | --- |
| Source members | 82 core/builder files + 14 client files + 14 canonical client files |
| Total member bytes | 32,993,978 |
| Physical source population | 4,470 functions, 44,361 blocks, 211,340 instructions |
| Source composition | `c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a` |
| Package index | `9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b` |
| Exact xz archive, 2,585,348 bytes | `4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9` |
| Expected native image | `a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef` |

The four `SOURCE.tar.xz.base64.000` through `.003` files contain the exact canonical base64 archive. The R54 entry verifies the complete part set, each part's length, canonical encoding and whole decoded archive identity, then delegates restoration/build to the unchanged `tools/current_runtime/r50.py`. Use `r54.py` for this transport format.

## Actual verification

The original-loader packaging run restored every member and verified all 113 source/index input paths before and after the operation. A separate isolated repository layout ran the new R54 entry, restored all 110 files, and rejected four real invalid inputs: changed archive bytes, a missing archive part, a changed package index, and an output path inside the source package.

The current source already has two independent original cold builds with identical native and object identities, all original 374 native cases passing, and complete current Owner and Query-67 diagnostics. The evidence and exact production-entry tests are in [the packaging verification directory](../../tools/current_runtime/r54_c8fd_portable_package_v1/README.md).

Current full SOURCE admission, the original 3,043-case integration population and full PyTorch acceptance remain separate work. The original-loader native command is exposed here; this package's two new verification jobs exercised source restoration and entry rejection behavior. Native/cgroup qualification is retained only by its separately recorded original runs.

## Prepare inspection-client v2 source

On Linux, the new source-only entry applies the exact failure-safe inspection client to an already restored R54 candidate:

```sh
make r54-source HT_R54_OUTPUT=/tmp/heptatorch-r54-source
make r54-inspection-v2-source \\
  HT_R54_INSPECTION_BASE=/tmp/heptatorch-r54-source/candidate \\
  HT_R54_INSPECTION_OUTPUT=/tmp/heptatorch-r54-inspection-v2
```

The equivalent second command is:

```sh
python3 -I -S -B tools/current_runtime/r54_inspection_v2.py \\
  --base /tmp/heptatorch-r54-source/candidate \\
  --output /tmp/heptatorch-r54-inspection-v2
```

The output contains `candidate/`, `PREPARED_SOURCE_INDEX.json`, `SOURCE_RELATION.json` and `REPORT.json`. The entry verifies the complete original 110-member tree, replays all four exact client edits and their full inverse, and checks all 110 output files before atomic no-replace publication. The 109 other members retain their exact bytes. The output and its `.staging` sibling must both be fresh; the parent directory must already exist.

Actual CLI verification reproduced all 110 members of the independently materialized H source tree, then verified that an existing 113-file output remains unchanged and a corrupted original client is rejected before directory creation. The [complete entry checks](../../tools/current_runtime/r54_inspection_v2_entry_checks_v1/README.md) retain the real commands and results.

This is a prepared source profile. It does not run a native image or inherit SOURCE, cold-build, original32 or original3043 qualification. The existing `r54-source` and `r54-native` commands continue to select their explicitly pinned baseline.
