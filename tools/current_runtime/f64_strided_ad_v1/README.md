# Native reverse differentiation for F64 strided views

This successor connects `as_strided` directly to the native F64 reverse graph.
For a dense tracked F64 leaf, an admitted view may select offsets, noncontiguous
strides, repeated addresses, zero strides, empty shapes and scalar shapes. Both
parent and view have rank at most 4 and at most 256 elements. Every nonempty
view address must belong to the parent's logical address set.

The HIA constructor records a genuine nonleaf edge and retains the existing
Storage/Version relationship. The native VJP initializes the complete parent
contribution and scatters each incoming view gradient to its parent coordinate.
Repeated addresses accumulate in view order. Distinct addresses copy their
incoming words directly, preserving the tested negative-zero seed. The existing
F64 binary and retained-gradient routes consume this same native mapping.
Python supplies requests and independently computes the expected coordinate
Jacobian in tests; it does not execute tensor arithmetic for the runtime.

## Source and build

Three complete function replacements and two helpers produce the following
identities. Complete old/new bodies, the preparer inverse, the earlier generator
and its exact SSA renaming are included.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Parent runtime | 11852756 | `b217d6dd49a0024ace0bfd92a5c908cb6ab5d79228a9e9a76336bb3595bb6e2c` |
| Parent aggregate | 12993735 | `62e39003d35c1521ea7e69b68270e8735f33d26fb8bc52ac7a41527e36b496a3` |
| Runtime | 11856163 | `926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8` |
| Aggregate | 12997142 | `d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e` |
| Native executable | 13770752 | `ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626` |

The successful fresh build executes all 31 compilers and the linker, reuses no
objects, and retains all fourteen original limits. It contains 3949 aggregate
functions and 3745 projected functions, with 32334 external calls under the
32768 limit. Its measured stack requirement is 362720 bytes. The complete
`taddr` definition moves from unit 04 to unit 03; its body remains unchanged.

The first native attempt stopped at unit 27 with exit 2 because the added branch
reused existing SSA parameter names. The exact renaming fixed that construction
error; the native compiler, resource limits and numerical test expectations
remain unchanged. Both complete attempts are archived.

## Actual numerical results

| Suite on this exact image | Passed / total |
| --- | ---: |
| Existing frontend, shape, leaf, SGD, module and sum tests | 260 / 260 |
| Existing Version, alias, derived-view and retained-audit tests | 52 / 52 |
| Previous weighted permutation VJP tests | 8 / 8 |
| Previous binary/permutation gradient tests | 9 / 9 |
| New strided-view tests | 16 / 16 |

All 345 cases actually execute on the image above. The new cases cover subset
and transpose layouts, overlapping and zero-stride coordinates, rank 4, empty
and scalar views, multiplication through an overlapping view, repeated retained
gradients, stale Saved versions, compound-frame rollback, freed-graph retries,
negative zero, the 256-element boundary, an atomic refusal at 257 elements, and
an exact out-of-bounds refusal. The identical new runner on the preceding ee294
image passes only the already-supported capacity refusal: 1/16, with the other
15 original failures preserved.

Three existing derived-view diagnostics still report explicit unsupported
arithmetic when a view was created before enabling its base's gradient flag.
Their passing refusal checks are not counted as support for that AD path.
Nested views, nonleaf parents, larger ranks/counts and the complete PyTorch
contracts remain open. These are single-cold results; paired/public physical
qualification and the separate scan480/84/36 matrices are not inherited.

## Reproduce from the completed ee294 source

Use the prepared parent source whose two whole-source pins are listed above,
and the original completed 3924 c0 native basis used by the integrated builder.
Choose absent output directories. From a checkout containing this package:

```sh
repo="$(pwd)"
pkg="$repo/tools/current_runtime/f64_strided_ad_v1"
parent=/absolute/completed-ee294/source
basis=/absolute/completed-3924/paired-native/native-first
work=/tmp/heptatorch-f64-strided
python3 -I -S -B "$pkg/prepare.py" --basis "$parent" \
  --delta "$pkg/delta-v2" --output "$work/source"
source_report_sha=$(python3 -I -S -B -c \
  'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' \
  "$work/source/source-report.json")
python3 -I -S -B "$repo/tools/current_runtime/scan_view_integration_v1/build.py" \
  --source "$work/source" --source-report-sha256 "$source_report_sha" \
  --basis "$basis" --tool-repository "$repo" --workers 4 \
  --output "$work/native-first"
```

`generate.py --source PARENT/runtime.hepta --output NEW_DIRECTORY` regenerates
`delta-v2`. Source reports include physical paths, so compute each fresh report
hash instead of reusing the historical report hash.

Repeat every finite numerical suite with the frozen executed bindings and test
files, retaining each runner's original assertions:

```sh
tests="$pkg/frozen-test-repository"
binary="$work/native-first/heptatorch"
native_sha=ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626
for checker in check_native.py check_permutation.py check_binary.py; do
  python3 -I -S -B "$pkg/$checker" --repository "$tests" \
    --binary "$binary" --sha256 "$native_sha" \
    --runtime-source "$work/source/runtime.hepta" --output "$work/$checker.actual"
done
python3 -I -S -B "$pkg/run-integrated-regressions.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --output "$work/regressions260"
python3 -I -S -B "$pkg/run-f64-lifecycle-regressions.py" \
  --repository "$tests" --binary "$binary" --sha256 "$native_sha" \
  --runtime-source "$work/source/runtime.hepta" --output "$work/f64-52"
```

## Complete original records

Ten archives preserve the two source preparations, failed and successful native
builds, the unchanged new runner's failed baseline, and all five successful
numerical suites. Each original gzip container is transported byte-for-byte.
Every original member, mode, process request, terminal, stream, runtime object
and protocol trace is checked by the independent archive reader:

```sh
python3 -I -S -B "$pkg/verify_archives.py" \
  --report "$work/archive-verification.json"
```

Add `--restore /absolute/new/directory` to restore all archived files. Restoring
records executes no native process and transfers no historical physical
qualification. The summary keeps both failed attempts' actual dispositions and
the separately verified successful runtime scope.
