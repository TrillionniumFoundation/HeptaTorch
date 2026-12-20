# Native F64 retained-view lifecycle and audit repair

This source change repairs F64 `as_strided` independent-leaf ownership,
retained-root gradient flag synchronization, and object auditing. It retains
native Storage/Version sharing and stale-Saved transaction checks. Tensor
computation remains in the HIA process.

`source-change.json` is the portable combined eleven-function change against
the original 3924-function aggregate. The first five repairs are inherited
from `f64_detach_owner_v1`, `rank5_leaf_dispatch_v1`, and
`alias_mutation_dispatch_v1`; this directory supplies six additional pairs of
original and replacement functions. Every original/replacement is SHA pinned.
The aggregate inverse is checked byte for byte.

## Additional functions

| Function | Purpose |
| --- | --- |
| `to_strided_view` | A successful F64 native alias owns its leaf identity while retaining its actual shared Storage and Version. |
| `f64mmad2806_previous_f64ad_node_valid` | Validate each live derived child, canonical root association, matching flags, incarnation, Storage/Version and exact retained-view count. All other original metadata guards remain. |
| `unifiedhalf2876_previous_leaf_requires_grad` | Synchronize existing derived-view flags using the existing native helper. Frame rollback covers every changed descriptor. |
| `f64ad_audit_node` | Audit a derived association through its fully validated root. Temporary field 616 must be zero or equal to the counter in field 600; the saved value is restored in the same block after validation succeeds or refuses. AD-edge admission retains its existing guard. |
| `halfmmad2962_previous_halfclone2806_audit_node` | Route only the F64 audit case through the checked audit predicate; preserve half-precision fallback. |
| `halfclone2806_global_dtype_audit` | Perform the existing view-accounting stage after node semantics and before the unchanged comparison of fields 600 and 616 and cleanup. This prevents temporary view counts from invalidating recursive Saved-graph validation. The initial zero-counter guard and every original callee are retained. |

## Reconstruction and evidence

Use the existing frozen native cold builder with an unchanged original basis:

```sh
python3 -I -S -B tools/current_runtime/f64_detach_owner_v1/build_candidate.py \
  --basis /path/to/original-native-basis \
  --aggregate /path/to/full-aggregate3924.hepta \
  --change tools/current_runtime/f64_retained_view_v1 \
  --change-spec source-change.json \
  --output /path/to/new-output-directory
```

The output directory must be new. This does not download a compiler, change
compiler limits, add imports, or alter exported function signatures.

The v9 candidate was cold compiled in all 31 units. 22 untouched objects match
the original bytes. The image is 13,656,064 bytes with SHA256
`93d0e30d1810592dd43740e33871e0a8fc242671279a6c88ab4f8d8e1b95f04f`.
The full aggregate SHA256 is
`d934fc2b4437a311b095193b56b360321121bb22b4c296883ea3b9ee2270ef55`.
External calls are 31,946; the maximum static stack path remains 354,192 bytes.
All original limits are unchanged.

See [regression scope](../../../tests/f64_detach_leaf_v1/RETAINED_VIEW_REGRESSIONS.md)
and the [machine-readable report](../../../tests/f64_detach_leaf_v1/evidence_retained/v9.report.json).
The trace archives retain earlier unsuccessful candidates, executed Python
source bytes, complete native frame pairs, and cold-build provenance.

## Remaining scope

The unchanged lifecycle matrix is 30/32. Both remaining cases construct a
transpose from an already tracked F64 source and still refuse with status 7.
The alias matrix is 8/8; the additional derived-boundary and audit-purity
matrices are 6/6 each. Existing derived F64 views with synchronized flags still
refuse unsupported multiplication (status 5) and direct backward (status 7).
These refusals are intentional boundaries until a real F64 view AD edge is
implemented. Passing the boundary tests does not establish view AD support.
The complete PyTorch rewrite and a subsequently integrated runtime are not
qualified by these independent candidate results.
