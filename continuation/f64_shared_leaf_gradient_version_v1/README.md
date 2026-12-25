# F64 private leaf-gradient merge candidate

This independent candidate changes one call in `f64dag_leaf_buffer_v1`. A repeated contribution that has not yet been published as a leaf's public gradient now uses the existing `f64dag_buffer_outofplace_sum_v1` helper. The existing accumulation path for an already-public gradient is unchanged, including its version increment.

## Evidence and qualification

The fixed Saved run 51684621468 / job 159768054347 completed cases 00–26 with the original comparisons and cleanup checks. Case 27, float64/shared-leaf-add-mul, failed the complete comparison. Its fixed reference uses x=2, z=3, y=x*z+x=8, dx=4 and dz=2, with gradient version 0. The old worker did not save its actual case-27 value before comparing it. The differing actual field is therefore unknown.

The source shows that the old private merge can reach an in-place sum and version bump before first public adoption. This is a source-supported candidate cause, not a reconstructed observation. The new worker saves the full actual and expected comparable values, their complete snapshots and error evidence before the original unchanged comparison. A failed assertion remains a failure.

The new aggregate is 2c1c2528057d9e90086b905391c501222f7ac6af, 14,696,969 bytes, SHA-256 7073fb42fc692ebf2df9babd335efb6173a2eb09d8639fa7cf132c48fe254584. Its complete one-function inverse restores the frozen 775ed aggregate, and the retained full ancestry reverses to 6fa. The original 775ed profile and all published workflows remain unchanged.

This package has not executed CPython, the HIA compiler, native regression or Torch. All new execution and numerical qualification flags remain false. The hosted review and peer reviews establish only their stated source and interface properties.

## Exact source boundary

- 4,230 aggregate functions, 43,453 blocks and 199,759 instructions remain unchanged in count.
- One definition and one call change. The other 4,229 aggregate definitions and 133 other local unit-18 definitions remain identical.
- All 53 modules and their interfaces remain present. The complete external-call census is 22,463, including the existing 58 support-unit call sites.
- The final 9bf client14 is unchanged.
- The original 14 compiler limits and all existing phase/tool limits remain unchanged.
- The expected unchanged object set is exactly the prior 45 objects minus scan3920v1_18.o: 44 objects. Each independent build still has 54 tool processes and 57 products.
- The inherited unreachable-block-only description is explicitly false for this new candidate, because this repair changes a reachable leaf-merge call.

The complete lifetime appendix retains the existing partial-graph finish and reference-aware collection paths. First-adopted gradients retain their original reference binding; unbound temporary contributions remain subject to the existing finish/collector path. The ordinary regression still requires all eight tables to be zero, no geometry holds and the original audit result. Source review does not replace those actual cleanup checks.

## Build and whole readback

Run from the exact current repository checkout under actual CPython 3.12 with `-I -S -B`. Keep the fixed retained checkout and all original receipts in their recorded locations. The profile is explicit:

`operator-inputs-gc-f64-leaf-version-v1`

```sh
python3.12 -I -S -B continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py \
  --mode build --profile operator-inputs-gc-f64-leaf-version-v1 \
  --repository CURRENT_ROOT \
  --input CURRENT_ROOT/continuation/f64_shared_leaf_gradient_version_v1/profile-v1/input.json \
  --input-sha256 77b41d0c2c4afbb7f30dc4b52c3fe4cc3f794760a30e25b94a898853effd24b8 \
  --retained-root RETAINED_ROOT --output PROFILE_ROOT

python3.12 -I -S -B continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py \
  --mode read --profile operator-inputs-gc-f64-leaf-version-v1 \
  --repository CURRENT_ROOT \
  --input CURRENT_ROOT/continuation/f64_shared_leaf_gradient_version_v1/profile-v1/input.json \
  --input-sha256 77b41d0c2c4afbb7f30dc4b52c3fe4cc3f794760a30e25b94a898853effd24b8 --output PROFILE_ROOT
```

The public reader is:

```python
read_profile(repository, input_path, input_sha256, profile_root,
             *, profile="operator-inputs-gc-f64-leaf-version-v1")
```

It reads the complete original recovery, all final source71/client14, both independent builds, all tool receipts, stop evidence, streams and products. It returns the original stable JSON readback shape. The full profile readback is retained separately from the native report under the fixed 64 MiB report limit.

The producer also exposes `--mode source` with the same required arguments plus `--recovery-scope`, excluding `--retained-root`. This is its original internal materialization contract. It does not claim that the historical 506 functional controls have run again. The original SOURCE108 client producer remains a separate required native admission.

Profile limits remain recovery parent 2040 s, recovery driver 900 s, source 600 s, each build 330 s, each tool 120 s, physical file/report 64 MiB and complete output tree 1 GiB.

## Original regression and native admission

The regression population remains the original 28 cases, 46 backward attempts and two before-None refusals. Saved errors retain the fixed distinct domains: F32 atomic status 10 or 6; F64 status-zero partial replies carrying 5 or 6. No case, numeric comparison, version comparison or cleanup requirement is removed.

The unchanged native API has ten positional arguments:

```python
run_native(A, custody, I, repository, binary, expected_binary_pin,
           reference_path, reference_pin, output, client_admission)
read_native(A, custody, I, repository, binary, expected_binary_pin,
            reference_path, reference_pin, output, client_admission)
```

Use the complete original utility and original 108-case SOURCE receipt. The admission object has exactly these three keys:

```json
{
  "original_client_source": {
    "path": "ABSOLUTE_ORIGINAL_108_REPORT",
    "pin": {"blob_sha": "EXACT_SHA", "bytes": 0, "sha256": "EXACT_SHA256"}
  },
  "profile_root": "ABSOLUTE_REPAIRED_PROFILE_ROOT",
  "profile_report": {
    "path": "ABSOLUTE_REPAIRED_PROFILE_ROOT/PROFILE.json",
    "pin": {"blob_sha": "EXACT_SHA", "bytes": 0, "sha256": "EXACT_SHA256"}
  }
}
```

The zero sizes above are placeholders, not accepted values. Use the actual complete identities. The worker requires the selected executable path and all three identity fields to match one of the two actual profile images. It fully reads the original 108-case admission, applies the complete four-literal 962-to-9bf client projection and checks all other 13 files unchanged.

The native CLI is:

```sh
python3.12 -I -S -B continuation/f64_shared_leaf_gradient_version_v1/profile-native-v1/native_backward.py run \
  --repository CURRENT_ROOT \
  --input CURRENT_ROOT/continuation/f64_shared_leaf_gradient_version_v1/profile-native-v1/native-input.json \
  --input-sha256 84b3934bee6ff1731def47fe9d273e216f86e34e4ec925dcdb4c423315ffdfb1 \
  --binary EXACT_PROFILE_IMAGE --binary-pin EXACT_THREE_ID_JSON \
  --reference EXACT_FIXED_REFERENCE_REPORT --reference-pin EXACT_THREE_ID_JSON \
  --client-admission EXACT_THREE_KEY_ADMISSION_JSON --output NATIVE_OUTPUT
```

Replace `run` with `read` for complete stopped-process replay. The reader replays the original Python public calls against retained transport and Owner evidence, rechecks every original result and cleanup requirement, and performs a fresh full profile read. The fixed Torch reference producer, its private process/environment checks and original single-child 600-second limit are unchanged.

## Publication and next submission

`READY-core-profile-native.json` is the minimal independently publishable package. Its manifest lists every new payload and the complete 111-file, 22,910,649-byte runtime dependency union. The 69-file profile subclosure and original client/reference dependencies remain explicit.

The deterministic hosted replay accepts two callbacks:

```javascript
await Function("return " + reviewRaw)()(readWholePinnedBlob, identityUTF8)
```

Serialize its returned value with `JSON.stringify(value, null, 2) + "\n"` using a real final newline. The complete sealed finding preserves 628 checks and 125 whole input identities, totaling 24,043,367 bytes. It verifies all three 15/6/10 literal routes, complete JSON inputs, protected definitions and aggregate inverses. This is a hosted source check, not a Python or HIA execution.

The actual Actions caller and workflow will be delivered separately. They are not prerequisites for publishing these immutable source/profile/native candidates. A later actual run must retain failures and complete case-27 values and must pass the unchanged original regression before acquiring any numerical qualification.
