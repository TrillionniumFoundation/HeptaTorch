# Direct185 Bool clone: actual reference and native execution entry points

This is an executable regression candidate, not an observation report. The core
SOURCE package is already separate. Its 304 SOURCE observations, this producer's
24 actual Torch calls, and each original/candidate native run remain pending
actual execution. Hosted whole-file checks do not execute CPython, HIA or Torch.

The HIA change is only `rankn_clone_common_store`: preserve its incoming raw
word through the unchanged typed store instead of canonicalizing Bool bytes.
There are no new HIA functions, blocks, calls, dtype admissions, public routes
or Python numeric fallbacks. The original source70 and original client14 stay
under the complete core contract. Existing public `Tensor.clone()` dispatch
does not reach this dedicated command in the inspected original path, so this
package does not qualify or change that public route.

## Fixed inputs and expected finite behavior

The exact cases module has24 inputs:19 Bool and5 unchanged-dtype regressions.
It covers scalar bytes00/01/02/7f/80/ff, the full256-byte alphabet, rank1/5/64,
permuted/gapped/overlapping/zero-stride layouts, singleton huge strides, two
empty layouts, channels-last and channels-last-3d. The other dtypes are F32,
I64,F64,F16,BF16, including complete signed-zero, infinity and NaN payload words.
All storage bytes are hex. Original Python integers remain complete; no hosted
JSON Number conversion is used for64-bit geometry.

The actual reference constructs each declared storage from raw bytes and calls
`source.clone()` once. It independently records full source/output Storage,
logical bytes, nine layout fields, version state and storage independence.
A result is saved before comparison. The producer fails closed if the actual
fixed wheel does not preserve the expected bytes. The source semantics commit
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and actual wheel commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e /2.15.0+cpu remain distinct.

The reference uses the original private preparation and all19 fixed helper
dependencies. It starts exactly one private x86-64 child with the original
600-second deadline, BASE3 environment, `-I -B` flags and unchanged
begin→finish→complete stopped read. The child retains48 before/after files,
the complete original private provenance and both process streams. Reading
these files later starts no Torch process and accesses no network.

Native execution uses the original complete client14's transport and direct
`147/version1/action1` raw constructor, `185/version1/action1` clone,
`147/action3` values, `147/action5` release and53 audit. It observes actual
acceptance of every raw Bool byte; it does not change constructor admission.

For each of24 cases, the worker creates the input, reads it, clones it, reads
the clone, releases the input, reads the surviving clone, then releases it.
On one alphabet input it also sends three malformed185 frames:version2,
action2 and nonzero reserved32. Each must produce actual status7 with identical
complete Owner pointer/length/live/raw bytes; the very next application frame
must successfully clone again. The independent continuation is read and released.
No synthetic native reply is used.

Each run therefore requires182 actual frames:one original session settings
frame,181 declared calls,24 primary copies,3 format refusals and3 immediate
continuations. It retains363 complete Owner observations and performs an audit.
The original mode expects the existing normalization to differ from the actual
reference on14 Bool cases; the candidate mode expects zero mismatches. These
numbers are assertions on future execution, not results obtained here.

The live worker and pure stopped reader use the same full case schedule.
The reader reconstructs every request from fixed input data and actual handles,
rechecks all envelopes/responses/journal records and executable before/after
digests, consumes every original Owner in order, checks complete input witnesses,
all nine output fields, storage/version independence and releases. Gzip is one
complete CRC-checked stream, bounded by the existing64MiB Owner limit.
The return value contains selected original inputs, not a caller's global custody.

## Source/build qualification boundary

Each native run and stopped read reopens the complete core SOURCE report,
reruns the original70/14 full derivation and all304 core controls, and reopens
the entire independent actual24 reference. The worker binds the complete selected
executable by Git-blob identity, length and SHA256 before and after execution.
It deliberately does not independently prove that this executable came from a
particular cold compile/link. The outer caller must verify the full original
builder, source manifest, objects, compile/link receipts and image identity.
Both `cold_binary_derivation_proved_by_this_worker` and public/full-PyTorch
qualification remain false. Observed values on the explicit executable are
reported separately.

The planned outer closure is one original-source cold image and two independent
candidate cold images from the same complete source recovery, with all original
builder limits preserved. The fixed actual24 reference is produced once and
fully reread for each image. This package adds no workflow or download budget;
the independent Actions caller is the next implementation step.

## Complete CLI interfaces

All paths below are explicit absolute paths. The repository is the current
working directory. Use actual isolated CPython3.12. The external output
directories must be fresh, and the reference environment must already have
been prepared by the existing fixed private preparation mechanism.

Core SOURCE producer (unchanged):
```sh
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/apply_repair.py \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/input.json \
  --input-sha256 733fd52faa65b15c49fe4858b3220c4cad20dc884da741ef68971e7123ac5d8b \
  --source ORIGINAL_SOURCE70 --client ORIGINAL_CLIENT14 --output SOURCE_OUTPUT
```

Reference SOURCE and actual parent:
```sh
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/reference_clone.py source \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/clone-reference-input.json \
  --input-sha256 e7e239dd88a22472c277f88f9f6edb2bd3133f8e6830c3b61b1fee409c6a8229
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/reference_clone.py run \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/clone-reference-input.json \
  --input-sha256 e7e239dd88a22472c277f88f9f6edb2bd3133f8e6830c3b61b1fee409c6a8229 \
  --reference-root PREPARED_PRIVATE_ROOT --output REFERENCE_OUTPUT
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/reference_clone.py read \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/clone-reference-input.json \
  --input-sha256 e7e239dd88a22472c277f88f9f6edb2bd3133f8e6830c3b61b1fee409c6a8229 --output REFERENCE_OUTPUT
```

The internal child mode is invoked only by that parent's original supervisor:
`PRIVATE_PYTHON -I -B reference_clone.py child`, with the same repository/input
arguments plus `--reference-root`, `--selection clone-byte-batch` and its fresh
private `--output`. It retains the original600-second process boundary.

Native SOURCE and execution/read:
```sh
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/native_clone.py source \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/native-input.json \
  --input-sha256 8ffe1625433bc8d50a1f980d011f39a7375b7c654b63cebf2360f4a98e5d9cec
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/native_clone.py run \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/native-input.json \
  --input-sha256 8ffe1625433bc8d50a1f980d011f39a7375b7c654b63cebf2360f4a98e5d9cec \
  --invocation INVOCATION_JSON --invocation-sha256 INVOCATION_SHA256 --output NATIVE_OUTPUT
python3.12 -I -S -B REPO/continuation/bool_clone_raw_preservation_v1/native_clone.py read \
  --repository REPO --input REPO/continuation/bool_clone_raw_preservation_v1/native-input.json \
  --input-sha256 8ffe1625433bc8d50a1f980d011f39a7375b7c654b63cebf2360f4a98e5d9cec \
  --invocation INVOCATION_JSON --invocation-sha256 INVOCATION_SHA256 --output NATIVE_OUTPUT
```

The complete caller-produced invocation has exactly these keys:
```json
{
  "schema": "heptatorch.raw-bool-clone.native-invocation.v1",
  "mode": "candidate",
  "binary": {"path": "/absolute/verified/image", "blob_sha": "EXACT40HEX", "bytes": 1, "sha256": "EXACT64HEX"},
  "source_admission": {"path": "/absolute/SOURCE_OUTPUT/REPORT.json", "pin": {"blob_sha": "EXACT40HEX", "bytes": 1, "sha256": "EXACT64HEX"}},
  "reference_directory": "/absolute/REFERENCE_OUTPUT"
}
```
The identity values are placeholders in this documentation only. The caller
computes and binds complete actual bytes before invoking the worker. The
baseline invocation differs in `mode` and the independently verified binary.

## Python APIs for the outer caller

- `reference_clone.bootstrap(repository,input_path,input_sha256,*,torch_child=False)`
  returns `A,custody,I,root,R,modules,bodies,selection`.
- `reference_clone.case_plan(A,R,modules,selection)` returns the one24-call plan.
- `reference_clone.run(args)` is the actual one-child parent;
  `read_complete_reference(repository,input_path,input_sha256,output)` is its
  full pure stopped reader.
- `native_clone.bootstrap(repository,input_path,input_sha256)` returns
  `A,custody,I,root,modules`.
- `native_clone.source_controls(A,modules)` executes28 pure encoding controls.
- `native_clone.run_native_clone(A,custody,I,root,modules,invocation,output)`
  runs one explicit image and returns its full stopped readback.
- `native_clone.read_native_clone(A,custody,I,root,modules,invocation,output)`
  starts no process and reconstructs all original results.
- `cases.cases()`, `case_identity()`, `validate_case(row)`,
  `expected_input(row)`, `validate_metadata(value)`,
  `logical_bytes(physical,shape,strides,offset,width)`,
  `wire_create(row,Payload)`, `canonical_command(handle,*,version=1,action=1,reserved=0)`
  and `baseline_copy(reference)` are finite input/byte-address helpers.

The READY file contains every new payload and the union of all fixed
dependencies, including the original19 private-reference dependencies and
core SOURCE closure. The2,227,036-byte official-wheel member inventory remains
the original logical file, reconstructed only through its existing physical
parts mechanism. No signed URL or old artifact/log session is reused.
