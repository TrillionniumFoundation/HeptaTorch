# Native F64 binary gradients through tracked permutation views

This successor admits existing tracked F64 leaf permutation views as operands
of native addition and multiplication. Native HIA composes each operand gradient
with the inverse permutation and accumulates into shared or independent leaves.
Retained view/result gradients, Saved refusal, same-frame rollback and freed-graph
rejection retain their original contracts. Arbitrary permutations of binary
operation results are not claimed by this profile.

Four complete replacements and two helpers extend the fc0a7e parent. The runtime
has 3743 functions and the full aggregate has 3947. Source inverses, unchanged
bodies, 31 units and all original limits remain checked. External calls are
32317/32768; stack requirement is 363232 bytes. The recorded cold build used
32 tools and no existing objects; its budgets remained 1200 seconds total and
120 seconds per tool.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Parent runtime | 11850441 | `fc0a7e47e1656a4f46dda6a44b3fa5989027cb9d9503655bcafa5aa5b4e950b5` |
| Parent aggregate | 12991420 | `247db395409cd6fa91b82abfc352ffc62d55170638beaf7af2e3f3a0de885a0c` |
| Current runtime | 11852756 | `b217d6dd49a0024ace0bfd92a5c908cb6ab5d79228a9e9a76336bb3595bb6e2c` |
| Current aggregate | 12993735 | `62e39003d35c1521ea7e69b68270e8735f33d26fb8bc52ac7a41527e36b496a3` |
| Current native | 13766656 | `ee294e5464c3b3f03e06faaf0436f7224775d01e933bf9b4f32d66dd16acac4e` |

## Reproduce

Use a checkout containing the published `native-scan-view-build` entry and its
completed pinned 3924 c0 basis. The parent entry documents obtaining that basis.
Set these paths and choose new output directories:

```sh
repo="$(pwd)"
parent="$repo/tools/current_runtime/f64_permute_ad_v1"
pkg="$repo/tools/current_runtime/f64_binary_permute_ad_v1"
work=/tmp/heptatorch-f64-binary-permute-reproduction
basis=/absolute/completed-3924/paired-native/native-first
aggregate=/absolute/completed-3924/tracked-leaf-v4/generated/aggregate.hepta
make native-scan-view-build HT_SCAN_VIEW_BASIS="$basis" \
  HT_SCAN_VIEW_AGGREGATE="$aggregate" HT_SCAN_VIEW_OUTPUT="$work/parent"
python3 -I -S -B "$parent/prepare.py" --basis "$work/parent/source" \
  --delta "$parent/delta-v3" --output "$work/f64-parent"
python3 -I -S -B "$pkg/prepare.py" --basis "$work/f64-parent" \
  --delta "$pkg/delta-v1" --output "$work/source"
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
`generate.py --source PARENT/runtime.hepta --output NEW_DIRECTORY`
regenerates the checked-in complete `delta-v1`.

## Repeat the numerical suites

The frozen test repository preserves the exact executed binding/test files in
their original relative layout. Every runner retains its assertions and budgets.

```sh
tests="$pkg/frozen-test-repository"
binary="$work/native-first/heptatorch"
native_sha=ee294e5464c3b3f03e06faaf0436f7224775d01e933bf9b4f32d66dd16acac4e
python3 -I -S -B "$pkg/check_native.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --runtime-source "$work/source/runtime.hepta" --output "$work/checks9"
python3 -I -S -B "$pkg/check_parent8.py" \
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

## Recorded results and preserved failures

The unchanged nine-case checker originally returned 0/9 PASS on the 588 parent;
all nine cases were rejected with native status 5. On ee294 it passes 9/9,
covering shared and independent parents, two views, leaf plus view, retained and
repeated gradients, Saved refusal 6, same-frame rollback 6, and freed retry 5.

| Current ee294 suite | Passed / total |
| --- | ---: |
| Existing frontend, view, leaf, optimizer, module and sum suites | 260 / 260 |
| Four F64 lifecycle matrices | 52 / 52 |
| Parent permutation VJP checks | 8 / 8 |
| New binary/permutation checks | 9 / 9 |
| Unchanged original scan lifecycle checks | 22 / 22 |
| Frozen reconstructed F64 controls | 4 / 4 |

All 355 current cases executed on the specified ee294 physical image. The last
26 retain their unchanged runner and six binding modules. The four controls
retain their explicit reconstructed identity. No old physical qualification is
transferred; missing historical originals remain missing and full PyTorch parity
is incomplete.

The initial source attempt failed and remains a complete failed archive. The
native build itself completed all 32 tools; its first archive was interrupted by
ENOSPC, leaving a 727829-byte partial gzip. The later read-only recovery preserved
179 original members, including that partial container. The original build was
not replayed. Its archive result remains
`PASS_ARCHIVE_RECOVERY_ORIGINAL_PROCESS_ONLY`; the failed first archive is not
relabeled as a successful archive.

## Verify complete archives

Nine exact gzip containers preserve both source attempts, the recovered native
outputs, the failing baseline, all current numerical suites and the complete
22+4 executions. Raw requests/responses, source snapshots, requests, exits,
reports, generated sources, objects and image bytes are included.

```sh
python3 -I -S -B "$pkg/verify_archives.py" \
  --report "$work/archive-verification.json"
```

Add `--restore /absolute/new/directory` to materialize all members. The verifier
checks every container, member byte, mode, population and gzip completion. A
content-custody PASS does not change an original process's failed status; each
original status is reported separately. No native/Torch process is executed by
verification. Restored files receive new filesystem identities and acquire no
physical qualification from restoration.
