# Bounded Tensor truth-value successor

This isolated candidate fixes the public Python `Tensor.__bool__` method from main commit `238307df6b3c7f2b7dd7cff2762c9fdec205f0eb`. The existing method delegates immediately to `item()`; its empty and multiple-element inputs therefore raise `ValueError("item() requires exactly one Tensor element")`. The new method checks the actual native cardinality first and raises the two distinct PyTorch `RuntimeError` messages. A singleton still uses the complete original native `item()` path. The existing session RLock covers both queries.

The exact reference is PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`: `aten/src/ATen/native/prim_native_functions.cpp::is_nonzero` and `tools/autograd/templates/python_variable_methods.cpp::THPVariable_bool_scalar`. Both complete original files and the license are retained under `primary/`. Their identities and the whole-file forward/inverse transformation are in `derivation.json`.

## Scope

The candidate contains all fourteen default main client files. Only the 57-byte `Tensor.__bool__` method changes; all other bytes of that file and all thirteen sibling files remain identical. The independent `item()` API and its current exceptions are preserved. No HIA function, numerical implementation, allocation operation, Owner format, ABI, native image, existing production workflow, or existing fixture changes.

This is a separate candidate of main's default `bindings/python/heptatorch` profile. It does not replace the separately materialized r46 integrated client, does not transfer any prior execution result to the candidate, and does not claim complete PyTorch compatibility.

## Functional cases

The fixed 79 cases contain 55 singleton results and 24 ambiguity errors. They cover Bool, Int64, Float32, Float64, Complex64, and Complex128; positive/negative zero, nonzero values, integer extremes, floating subnormal values, infinities and NaNs; scalar and rank-four singleton shapes; a singleton view with a storage offset and nonstandard stride; two empty shapes; multiple-element contiguous and transposed views; and four floating gradient leaves.

Each case exercises Python `bool`, `if`, `not`, `and`, and `or`, including the actual short-circuit return-object identity. The native runner also checks the unchanged `item()` result/error contract. This gives 395 truth operations per complete pass.

## Actual CPython SOURCE entry

Run from the repository root with CPython 3.12:

```sh
/usr/bin/python3.12 -I -S -B continuation/public_tensor_truth_value_v1/run_source.py \
  --repository "$PWD" \
  --input "$PWD/continuation/public_tensor_truth_value_v1/input.json" \
  --input-sha256 INPUT_SHA256 \
  --output "$RUNNER_TEMP/truth-source-output"
```

The input digest is fixed by the published workflow. The output must be fresh and outside the checkout. This entry imports the full candidate package and calls the actual `Tensor`, `TensorSession._handle`, `metadata`, `numel`, `item`, and byte decoder against explicit fixed protocol fixtures. It also executes the exact original method to reproduce all 24 prior exception mismatches, checks malformed metadata/value and released/closed state propagation, and verifies the complete whole-method inverse. It starts **no HIA process** and is labelled SOURCE-only throughout.

The independent workflow runs this entry with a 600-second deadline and 30-second kill-after. It retains the complete report, stdout, stderr and exit code even on failure, emits whole framed content or an explicit index within a single 2 MiB budget, and uploads the complete directory. It checks out only its exact input files.

## Actual native entry

```sh
/usr/bin/python3.12 -I -S -B continuation/public_tensor_truth_value_v1/run_native.py \
  --repository "$PWD" \
  --input "$PWD/continuation/public_tensor_truth_value_v1/input.json" \
  --input-sha256 INPUT_SHA256 \
  --binary /absolute/path/to/verified/heptatorch \
  --output "$RUNNER_TEMP/truth-native-output"
```

The native entry only accepts the unchanged, fully read ELF image of 16,101,376 bytes and SHA256 `4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747`. The image identity comes from main's fixed `hardsigmoid_client_integration_r46_v1/SOURCE_INPUTS.json`, retained in `basis/`. The caller must supply that actual image; this package neither downloads a historical artifact nor fabricates a build result. Its original source build entry is `tools/current_runtime/hardsigmoid_inplace_r46_v1/build.py`; rebuilding its complete source70/toolchain contract remains a separate prerequisite when the image is unavailable.

Before executing HIA, the native entry repeats this candidate's actual SOURCE tests in the same run. It then creates every case through the original HIA `TensorSession.from_bytes` and view APIs. Every truth operation must use only the original metadata and scalar-getter frames. A nonsingleton must never request element values. Complete native metadata, logical bytes, every Owner byte and the Owner pointer must remain unchanged. The original full Owner observer and transport are copied byte-for-byte. All public handles must be released, the native audit must pass, and only descriptor-page allocations may remain.

A second fresh HIA process replays every complete request/response and every complete Owner capture. Both original and replay processes must terminate with exit zero, both EOFs, no extra stdout and empty stderr. Full traces, compressed Owner images, per-case results and all failure tracebacks are retained. Only a completed run can establish the bounded native result; the SOURCE workflow cannot do so.

## Current status

The implementation and hosted whole-byte review are candidates. Actual CPython execution and actual native execution are pending until their concrete run reports exist. `full_PyTorch_qualification` remains false. The acceptance ledger is unchanged.
