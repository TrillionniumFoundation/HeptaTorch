# Recover the portable source parent from CI17

`recover.py` makes the complete composed-source parent available on a fresh
Linux checkout without access to the historical execution host. It reads the
unchanged artifact from successful [CI17 v2 run 52191543114](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52191543114),
artifact ID `18010301120` (`cast-half-saved-query-release-ssa-source-v2-52191543114-1`).

The entire 253,129,631-byte ZIP must have SHA-256
`273ee3f74c9b989ea1c686f82c79062d818cf22d05007f74be3cb9e10fc6ea79`.
The recovery then checks every required content against the independent
`composed_half_query_ssa_source_r47_v1/EXPECTED_PARENT_INDEX.json`, SHA-256
`0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770`.

```sh
python3 -I -S -B tools/current_runtime/ci17_parent_recovery_r47_v1/recover.py \
  --archive /absolute/ci17_source.zip \
  --output /absolute/fresh-source-parent

python3 -I -S -B tools/current_runtime/composed_half_query_ssa_source_r47_v1/materialize.py \
  --base-assembly /absolute/fresh-source-parent/candidate \
  --base-index /absolute/fresh-source-parent/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-composed41fa
```

The first command recovers exactly 82 source files and both 14-file clients:
110 files and 32,784,215 bytes. It preserves every non-location index field and
writes the original ZIP member, old locator, new locator, length and digest for
each file to `RECOVERY.json`. All required archive contents are checked before
the output directory is created. Duplicate ZIP entries, duplicate JSON keys,
unsafe paths, changed input files, unexpected hashes and existing output paths
are rejected. Downloading the artifact is a separate authenticated GitHub action;
the recovery program performs no network access.

The second command is the existing frozen source transformation and SSA repair.
Run it within its declared 180-second / 2-GiB source budget. Its successful
`repaired/candidate` contents match the frozen `41fa` endpoint. Recovery alone
does not execute that transformation, the compiler, the linker, or a native
workload.

## Recorded verification

The 110-file recovery has executed on a fresh checkout and passed all full-byte
content checks. The paired CI17 job log reports 17 completed source stages and
`PASS_NEW_CI_ORIGINAL16_AND_HALF_SAVED_QUERY_RELEASE_SSA_SOURCE_ONLY`.
Its `FINAL_REPORT.json` is 267,597 bytes with SHA-256
`05fb9c353934f0fafa7eea7ee262c4f991e7518b28bebdd21843e9f4b676c2f5`.
That report explicitly records `native_executed=false`. Later source stages,
cold builds and numerical populations have their own execution results.
