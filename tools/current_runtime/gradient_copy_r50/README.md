# Live complex cast owner audit

`apply.py` connects complex64 and complex128 ToCopy nodes to the existing
`native_half_cast_fill_audit_r47_v1` validator. The original selector admitted
bfloat16 and complex-half nodes only. A live complex64/complex128 cast could
therefore fail the global dtype/owner audit before backward or any gradient
mutation. `copy_` correctly rejected that pre-existing inconsistency.

The patch adds six HIA instructions to one existing function in
`scan3920v1_11.hepta`. It preserves the complete cast-graph validation and its
requirements: a valid prior descriptor, rank at most four, a tracked non-view
node of kind 64162, and graph state 2. Copy admission, shape/alias checks,
reference accounting, mutation, and version increments retain their existing
implementations.

## Apply and run

Run from the repository root with a complete 82 + 14 + 14 source assembly and
a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/gradient_copy_r50/apply.py \
  --assembly /path/to/parent-assembly \
  --output /path/to/fresh-patched-assembly
```

The transform checks the exact original helper body, original builder identity,
all 14 resource limits, 64 units, 4,455 functions, and every unchanged function
and signature. It updates the aggregate, the owning unit, and the source
manifest together. Both 14-file clients are copied unchanged. A repeated
application is rejected because its helper preimage no longer matches.

Use the unchanged `source82/tools/current_runtime/build.py` from that assembly
with the exact restored compiler and linker to create a fresh native image.
Then run the regression controller against the selected current client:

```sh
python3 -I -S -B tests/gradient_copy_r50/run.py \
  --client /path/to/fresh-patched-assembly/client14 \
  --binary /path/to/fresh-native/heptatorch \
  --output /path/to/fresh-test-output
```

The fixed population contains 48 positive cases and five rejection controls.
Positive cases cover float32/float64 sources, complex64/complex128 targets,
rank 0–4, and retained intermediate gradients. They audit the live graph after
cast, backward, gradient materialization, copy, and add; check gradient object
identity, independent retained-gradient storage, values, and exact version
increments; and require a clean native process exit. The rejection controls
preserve tracked-leaf, shape, dtype, alias-overlap, and internal-overlap rules.

## Recorded local validation

The records in `tests/gradient_copy_r50/validation/` refer to the complex v5
source plus this single-function change:

| Check | Observed result |
| --- | --- |
| Fresh compiler/linker invocations | 64 + 1; no reused objects |
| Original limits | All 14 preserved |
| Native image | 16,723,968 bytes; 53,248 bytes below the image limit |
| Maximum call-path stack | 456,912 bytes; 461,008 bytes with startup reserve |
| Local cold build | 126.399 seconds; 600-second wall limit; 4 GiB address-space limit |
| Current client native regression | 53/53; 375 successful live audit checkpoints |
| Unpatched v5 control | Rejected with status 9 at the first live-cast audit |
| Frozen complex numerical controller | 160/160 against its Torch reference |
| Complex controller with live checkpoints | 160/160; 1,120 live audits |
| Seed/gradient alias and mutation controller | 40/40; 200 live audits |
| Existing real cast regression | 24/24; 108 live audits |

`JOINT_VALIDATION.json` identifies the four companion reports, their exact
controller/reference identities, and the same native image. The numerical and
live-checkpoint 160-case runs use the same population and are recorded as
separate executions rather than 320 distinct test cases.

The native image SHA-256 is
`5e43b650a68cebf9402f93bcd9988f4a1e74ba0803631447044ed0a4c9fde0cc`.
The local build is new execution evidence, not the historical cgroup
qualification. The legacy `canonical-client14` has no `Tensor.copy_` method;
its attempted 53-case run is retained separately as an API boundary and is
not counted as passing coverage. This targeted result does not establish
whole-owner wire qualification or completion of the full PyTorch rewrite.
