# Original strided-view qualification on joint 2350

This package reruns both complete frozen `tests/rankn_strided_view_v1` gates
against the same joint 2350 ELF used by the triangular-write differential gate.
It does not inherit a numerical or ownership result from the earlier 2326 image.

## Preserved tests and scope

The original population remains exactly 216 partial-alias and transpose-alias
recipes selected from the unchanged 6660-row actual PyTorch observation bundle.
The selected-population SHA256 is
`bf45d63a6d34a23c38a039164742020b5d5ed6fe6fc02a033305933d7e6a480a`.
The native gate reads the complete original 6660-row reference before selecting
the original construction observations. No replacement reference is generated.

The complete original native functions `load`, `command`, `population`,
`check_view`, `execute`, and `controls` remain byte for byte identical. Each
construction comparison still checks the original source, destination, base
chain, all physical and logical bytes, geometry, storage relationships, and
Version observations. The original native lifetime sequence then checks view
chain flattening, survival after all public parents are released, mutation
through the surviving view, shared Version, and complete final reclamation.
These later lifetime operations retain their original native structural
predicates; this package does not claim a new actual PyTorch observation of
that later trajectory.

All original controls remain present: 42 native geometry and lifetime cases,
12 explicit AD refusals, 12 header/handle/range refusals, and eight invalid
geometry refusals. The complete original pure-reader loop, raw frame checks,
Owner reconstruction, controls, and aggregate assertions are also unchanged.

## Exact source adaptation

`derive.py` checks the complete two original files and `edits.json`, applies
five native and three reader edits, and reverses every edit to recover every
original source byte. It separately checks every retained native function and
the entire raw replay region. The changes are limited to joint-image
admission, explicit source/ELF CLI identities, the complete producer census,
and source-inverse receipts in the reports.

The new admission reuses the frozen complete reader from
`tests/rankn_triangle_write_overlap_v1/admission.py`. Its entire file and the
joint build reader are hash bound. Every actual bound source, build input,
stream, product, and ancestor report is read again. Both supported parent
routes retain their own complete census; no local provided-parent file count
is imposed on the full reconstruction route.

Run the source proof without executing a native image:

```sh
python3 -I -S -B tests/triangle_write_with_views_strided_v1/derive.py \
  --output /fresh/path/strided-source-inverses
```

Run the original complete native gate:

```sh
python3 -I -S -B tests/triangle_write_with_views_strided_v1/native.py \
  --runtime /path/to/native-first/heptatorch \
  --build-report /path/to/paired2350/report.json \
  --reference /path/to/original/write-reference \
  --source-sha256 SOURCE_SHA256 \
  --native-sha256 ELF_SHA256 \
  --output /fresh/path/strided-native
```

Read every original native record without executing the native image or Torch:

```sh
python3 -I -S -B tests/triangle_write_with_views_strided_v1/replay.py \
  --native /path/to/strided-native \
  --runtime /path/to/native-first/heptatorch \
  --build-report /path/to/paired2350/report.json \
  --reference /path/to/original/write-reference \
  --source-sha256 SOURCE_SHA256 \
  --native-sha256 ELF_SHA256 \
  --output /fresh/path/strided-replay
```

The original native and reader schemas and successful status names are
preserved. The additional `source_derivation` fields bind the complete
original-source inverse. Source proof alone is not native qualification.

This gate does not execute triangular writes, qualify AD views, test native
allocation exhaustion, establish exception message parity, or complete the
full PyTorch rewrite. Those scopes require their own actual execution and
reports.

## Actual local 2350 result

Both complete gates were executed on source SHA256
`2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a`
and ELF SHA256
`f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e`.
The native run and pure reader each exited zero with empty stderr.

| Observed result | Count |
| --- | ---: |
| Actual construction comparisons | 216 |
| Native geometry and lifetime controls | 42 |
| Explicit AD refusals | 12 |
| Original frames | 2,912 |
| Complete Owner observations | 3,269 |
| Complete rollback frames | 896 |
| Original files read by the pure reader | 5,476 |
| Complete logical Owner bytes read | 2,285,109,456 |

The complete native report SHA256 is
`057f8ac3899fb315b57a5fcf08c17b3182786238b45e77d744c0236d14cd7d2c`;
the complete pure-reader report SHA256 is
`ee53fe8b0859a9883cb4b3e62a4ffa506308989bf803912ec8b0c3f0fd5a09be`.
These results are specific to the stated source and ELF.
