# Native F64 tracked permutation views

This successor supports tracked transpose and permutation of dense F64 leaves,
rank at most 4 and element count at most 256. HIA performs the forward view and
weighted VJP, including prebound/repeated accumulation, retained view gradients,
all-element sum, empty tensors and scalars. Binary-operation-derived tracked
permutation views remain outside this qualified scope.

Six complete function replacements and five helpers produce a 3741-function
runtime and 3945-function aggregate. The preparer verifies complete inverses,
unchanged bodies and 31 units under all original limits. There are 32312 external
calls under the original 32768 limit. The recorded candidate has one successful
cold build, 32 tools, no reused objects and a 363232-byte stack requirement.
The original 1200-second build and 120-second per-tool budgets remain.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Parent runtime | 11828699 | `2248d9d06784e5daadbfb277581bb7aaa69c43b48c8b0cbb0dfad83d4cf4449e` |
| Parent aggregate | 12969678 | `cee4f3851d6425adc3700f7d3e7a14e37414409ee941192eddbf31c3beb9c2bb` |
| New runtime | 11850441 | `fc0a7e47e1656a4f46dda6a44b3fa5989027cb9d9503655bcafa5aa5b4e950b5` |
| New aggregate | 12991420 | `247db395409cd6fa91b82abfc352ffc62d55170638beaf7af2e3f3a0de885a0c` |
| Native image | 13762560 | `588ccc7ceb21c4c1410dac826f0d4ef3531804d88537640669fa7f93785570aa` |

## Reproduce

Use a checkout containing the published `native-scan-view-build` entry and its
completed pinned 3924 c0 basis. The parent entry documents obtaining that basis.
Set these paths and choose new output directories:

```sh
repo="$(pwd)"
pkg="$repo/tools/current_runtime/f64_permute_ad_v1"
work=/tmp/heptatorch-f64-permute-reproduction
basis=/absolute/completed-3924/paired-native/native-first
aggregate=/absolute/completed-3924/tracked-leaf-v4/generated/aggregate.hepta
make native-scan-view-build HT_SCAN_VIEW_BASIS="$basis" \
  HT_SCAN_VIEW_AGGREGATE="$aggregate" HT_SCAN_VIEW_OUTPUT="$work/parent"
python3 -I -S -B "$pkg/prepare.py" --basis "$work/parent/source" \
  --delta "$pkg/delta-v3" --output "$work/source"
source_report_sha=$(python3 -I -S -B -c \
  'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' \
  "$work/source/source-report.json")
python3 -I -S -B "$repo/tools/current_runtime/scan_view_integration_v1/build.py" \
  --source "$work/source" --source-report-sha256 "$source_report_sha" \
  --basis "$basis" --tool-repository "$repo" --workers 4 \
  --output "$work/native-first"
```

The successor preparer consumes the parent's `source`; the native builder uses
the original c0 basis for toolchain and original-object comparisons. Report
hashes include paths and must be recomputed. Content pins above remain fixed.
`generate.py --source PARENT/source/runtime.hepta --output NEW_DIRECTORY`
regenerates the checked-in complete `delta-v3`.

## Repeat the numerical suites

The frozen test repository preserves the exact executed binding/test files in
their original relative layout. Every runner retains its assertions and budgets.

```sh
tests="$pkg/frozen-test-repository"
binary="$work/native-first/heptatorch"
native_sha=588ccc7ceb21c4c1410dac826f0d4ef3531804d88537640669fa7f93785570aa
python3 -I -S -B "$pkg/check_native.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --runtime-source "$work/source/runtime.hepta" --output "$work/checks8"
python3 -I -S -B "$pkg/run-integrated-regressions.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --output "$work/regressions260"
python3 -I -S -B "$pkg/run-f64-lifecycle-regressions.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --runtime-source "$work/source/runtime.hepta" --output "$work/f64-52"
python3 -I -S -B "$pkg/lifecycle-tests/run_once.py" \
  --runner "$pkg/lifecycle-tests/original22/run_native.py" \
  --bindings "$tests/bindings/python" --binary "$binary" --sha256 "$native_sha" \
  --cases 22 --identity EXACT_ORIGINAL22 --output "$work/lifecycle22"
python3 -I -S -B "$pkg/lifecycle-tests/run_once.py" \
  --runner "$pkg/lifecycle-tests/f64controls4/run_native.py" \
  --bindings "$tests/bindings/python" --binary "$binary" --sha256 "$native_sha" \
  --cases 4 --identity FROZEN_RECONSTRUCTED_F64_CONTROLS4_V3 \
  --output "$work/lifecycle4"
```

## Recorded results

| Suite | Passed / total |
| --- | ---: |
| Existing frontend, view, leaf, optimizer, module and sum regressions | 260 / 260 |
| F64 versions, aliases, derived views and retained audits | 52 / 52 |
| New independent permutation VJP checks | 8 / 8 |
| Unchanged scan lifecycle suite | 22 / 22 |
| Frozen reconstructed F64 retained-sum/Saved controls | 4 / 4 |

All 346 cases executed on the specified 588 image. The additional 22+4 execution
used exact copies of the six previously executed binding modules. The four
controls retain their explicit reconstructed source identity. Missing historical
artifacts remain missing. Parent paired-build qualification is not transferred
to this new physical image; full PyTorch compatibility remains incomplete.

## Complete archive verification

Six archives preserve the successful source preparation, native build, 260-case
suites, 52-case matrices, eight new checks, and complete 22+4 executions. They
include raw protocol streams, source snapshots, requests, exits, reports,
generated sources, native objects and the image. Original gzip containers are
reconstructed exactly from the base64 parts.

```sh
python3 -I -S -B "$pkg/verify_archives.py" \
  --report "$work/archive-verification.json"
```

Add `--restore /absolute/new/directory` to materialize every member. The verifier
checks container pins, every member's bytes and mode, exact population and gzip
completion. It executes no native or Torch process. Restored files have new
filesystem identities and acquire no physical qualification from restoration.
`evidence/actual588-v1` contains full reports, original indices, transfer records
and the scope statement. Earlier attempts remain separate historical executions;
this packet describes the declared successful source and image only.
