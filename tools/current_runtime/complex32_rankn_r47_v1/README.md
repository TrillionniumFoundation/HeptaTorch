# Complex32 rank-N native cast/view increment

This package extends the frozen `complex32_native_integration_r47_v1`
source-v5 endpoint through the existing bounded rank-N HIA routes. The new
source-v10/native `1619ec85…` endpoint passes the six original rank-5/rank-6
cases 804–809 and the prior 24-case regression set, independently with both
clients. Each of the four native runs completes the original full Owner census,
final release audit, wire replay, and complete Owner snapshot replay.

These 30 cases are a scoped increment. The package does not claim complete
source257, original3043, complete SOURCE admission, or PyTorch replacement
closure. The parent composition separately adds the integer-target fix and
runs the larger unchanged populations. No integer-target or query-performance
change is included here.

## What changes

`RANKN_CLIENT.py` copies all 110 frozen files, adding dtype 13 to the existing
rank-N literal `requires_grad` admission in each client's `_rankn.py`. The
other 108 files remain byte-identical at this intermediate source-v6 stage.

`RANKN_NATIVE.py` then changes 28 complete HIA function bodies in the aggregate
source and their existing physical unit owners. It updates the corresponding
manifest hashes. It adds no imports, exports, units, or numerical fallback.

| Area | Concrete change |
| --- | --- |
| Literal, view and cast graph admission | Dtype 13 follows the existing bounded half routes with the existing rank, generation, version and ownership validators. Scan/product graph kinds are not added by the leaf admission. |
| Geometry and retained gradients | The existing full shape, stride, private-hold and binding checks admit high-rank complex-half descriptors. The rank limit remains 64. |
| Gradient arithmetic | Four-byte storage retains arithmetic tag 13. The packed real and imaginary half lanes are unpacked, independently added through the existing numerical helpers, rounded back to half, and repacked. The data is never added as one float32 word. |
| Graph metadata | The existing `_saved_dims` reader admits high-rank dtype 13. Its enclosing dtype set remains exactly 5, 6, 7, 8, 13; complex64 and complex128 retain the original inline rank limit. The implementation needs only one additional SSA slot. |
| View release | `ua2019_tensor_row_release` validates the tracked high-rank complex-half root while the view Tensor row remains live. It then reuses the existing generation-bound stable release route. It does not remove or weaken the incoming-reference census. |

The original six-instruction channel-layout repair and native-state-bound
warning helper from source-v5 remain unchanged. Fixing the native saved-axis
query also restores the existing warning helper's high-rank view traversal.
Warnings are checked by the unchanged original observer; this package makes no
generic claim about graph families outside those controls.

## Exact endpoint and validation

The immutable execution-host root is:

```text
ai395:/home/qq/HeptaTorch-work/r47-complex32-native-integration-39d4e389
```

| Artifact | SHA-256 |
| --- | --- |
| `source-v10/STATIC_SOURCE_INDEX.json` | `722a9dc622e9ff899b341a3eb8282f5289098999566f7b772f4bd96560351af9` |
| Final aggregate `runtime.hepta` | `9868de2edc9794502a789869eec3dcbc0a485f4ec93e3dddb1ffea9f37f30171` |
| `cold-v6/heptatorch` | `1619ec85f8504dce6b6df1f3502b97d9c32be35f20e523793321c041ef2dc82f` |

The fresh build runs all original 64 module compilations and the link. All 65
processes succeed under the original limits. The 16,764,928-byte executable
leaves 12,288 bytes below the unchanged 16-MiB image bound.

All 110 source/client files are read back. The unchanged SSA-capacity,
declaration-uniqueness and CFG guards check all 8,950 aggregate/physical function
bodies. The maximum SSA slot is 2,046, within the original 2,047 limit. All 14
original builder limits remain in the final index.

The exact native selections are:

- High rank: 804, 805, 806, 807, 808, 809. Each client has 6 exact matches and
  zero differences, including every original forward, backward, warning,
  gradient, graph and version observation.
- Prior regression: 72, 792, 793, 794, 795, 796, 864, 865, 866, 867, 868,
  990, 1080, 2250, 2251, 2254, 2864, 2865, 2872, 2873, 2878, 2879, 2884,
  2888. Each client has 24 exact matches and zero differences.

The complete original case792 Owner model also passes its three backward
steps, 18 negative controls and eight positive controls, visiting 363 HIA
functions. This is a model check, separate from the native runs.

The unchanged distinct batch/channel diagnostic passes four forward snapshots,
12 backward results, 12 complete gradient snapshots and 12 preservation
checks across both clients. Its nonuniform dyadic oracle detects channel/batch
ordering mistakes. These are additional diagnostic cases, outside original3043;
this diagnostic itself does not perform the Owner capture/replay protocol.

## Preserved first failures

`variants/` retains every prior native generator. The evidence archive preserves
the actual records, including:

1. The original source-v5 rank-5 case804 fails at source construction with a
   client TypeError. The source-v6 client-only change reaches native admission
   and exposes NativeError 7 on cases804–809.
2. Source-v7 reaches forward execution but exposes the missing complex-half
   gradient geometry admission, followed by NativeError 9 during cleanup.
3. Source-v8 passes case804 completely. Case805 has correct numerical and
   gradient results but fails the saved-axis metadata query, loses the expected
   warnings, and reports NativeError 9 while releasing its view.
4. The exact captured 29-command release tail reproduces the final NativeError
   9 in the complete HIA model. Source-v10 executes the same tail successfully.
   All captured lifetime queries are asserted byte-for-byte read-only. This
   diagnostic model is not labeled as native execution.
5. Source-v9/cold-v5 is retained as a compiled intermediate without a native
   behavioral qualification claim.

## Files and reconstruction

`ACTUAL_RESULTS.json` binds the source, build, image and complete control reports.
`EVIDENCE_LOCATION.json` binds the full frozen archive and its per-file index.
The archive retains full observations, differences, Owner snapshots, request
and response frames, replay records, original controllers and references,
complete structural proofs, and completed durable-job authority records.
Generated objects and executables are excluded; the portable source110 endpoint
and reproducible build are packaged separately by the parent release.

The host-side source reconstruction uses the pinned source-v5 index with
`RANKN_CLIENT.py`, then the resulting source-v6 index with `RANKN_NATIVE.py` and
the unchanged `complex32_native_integration_r47_v1/COMPLETE_ROUTES.py` driver.
The generators require exact frozen parent hashes and empty output directories.
Every replacement has a complete inverse; original source populations and
limits are retained. `DIAGNOSE_OWNER_MODEL.py` and `DIAGNOSE_RELEASE_MODEL.py`
operate on hash-checked actual Owner snapshots through the complete HIA model.
They explicitly mark model execution and do not substitute model results for
native qualification.
