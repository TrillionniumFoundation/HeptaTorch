# Canonical graph and public-error interface

This package reconstructs the full E source endpoint (82 HIA files and both 14-file Python interfaces) from the published highrank_f64_cast_nograd_fill_r47_v1 parent, applies the published canonical owned-graph ABI transform, and fixes two canonical public-error methods. All 82 HIA source files, all 14 matching clients, and the recorded native image remain byte-identical. The source transform has a complete inverse, verifies both full endpoints, and checks every other Python method body unchanged.

The canonical from_bytes constructor now uses the existing matching constructor's integer requires_grad error and validation order. Tensor.backward maps native status 12 to the original no-gradient RuntimeError. The native opcode, tensor handle, seed and retain_graph argument are preserved; other native failures are re-raised. Numerical execution remains in HIA.

## Reproduce the source and complete recorded comparisons

From the repository root, with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/canonical_graph_error_interface_r47_v1/materialize.py --output /tmp/heptatorch-canonical-graph-errors
```

The sibling highrank_f64_cast_nograd_fill_r47_v1 package and its declared ancestors must be present. An alternative exact parent location can be supplied with --parent-package. The verifier uses only Python's standard library, validates every package and parent file, rebuilds all 110 endpoint files, and recomputes all three complete original 3043-case comparisons using the frozen source-owned comparer. It reconstructs each original DIFFERENCES file byte-for-byte and verifies its SHA256; the large duplicate differences files are not stored as compressed transport records.

## Recorded execution

All three native runs used the same 16,769,024-byte a88b8cfb043916c019f7830a6b5da61ed8811d18472c9b5976d1ab8556e481d4 image, original 1200-second / 4-GiB resources, original reference, all 3043 cases, and original Owner/replay routines. Only the client-selection block was changed in the worker, with complete controller and request inverses. Every native run returned its original exit code 1 because the full comparison is still incomplete.

| Canonical endpoint | Matched | Mismatched | Differing fields |
| --- | ---: | ---: | ---: |
| Original canonical interface | 24 | 3019 | 6327 |
| Published owned-graph ABI | 122 | 2921 | 5815 |
| Owned-graph ABI plus two error methods | 175 | 2868 | 5302 |

The graph transform adds 98 matched cases with no matched-to-mismatched regression. The two public-error methods add 53 with no matched-to-mismatched regression. Final canonical and matching interfaces have byte-identical complete 3043-case observation files on this image. This equality does not mean PyTorch parity: 2868 original cases still differ.

Each original native run completed 24 batches, 48 clean native/replay processes and 12957 full Owner observations. The final two runs each recorded 184471 completed frames. The package includes full observation/reference records, all changed-case records, 13 actual execution authorities with complete request/input/terminal/witness/log bytes and API results, and original full readback reports. Raw wire and Owner files remain in their original host locations; this portable CLI verifies recorded evidence and performs no new native execution.

No full SOURCE admission, full PyTorch qualification, default development promotion, or long-session qualification is claimed. Original failed comparisons and all remaining differences are retained.

The first packaging attempt failed when previously completed observation files were absent. Its original six job files are preserved. All four missing observation files were restored from the published B observation bytes and the original D/E/canonical complete deltas, with every original byte count and SHA256 matched; no new observation run was substituted. The restoration's full actual records are included.
