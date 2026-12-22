# Native F64 alpha rounding and gradient storage ownership

This source package fixes the bounded F64 alpha cross-view regressions observed in the pinned `d6dd5723` candidate. It contains complete before/after HIA functions, the added scalar-tail function, deterministic placement manifests, a guarded reconstruction entry, and the original validation reports.

## Behavior

The alpha implementation now preserves the observed F64 scalar-tail rounding order. The buffered backward scheduler uses the corrected ready-node order. Gradient-buffer accumulation mutates a buffer in place only when its native storage record has exactly one strong reference, in addition to the existing descriptor checks. Aliased storage takes the existing out-of-place path, preserving the version observed through public gradient views.

The package also includes the complete F64 `no_grad` fill admission change used by this candidate. The separate F64 no-grad-view audit and retained-view history regressions remain open.

## Reconstruct the exact source

Start with the complete source basis produced by [alpha_f64_joint_source_r39_v1](../alpha_f64_joint_source_r39_v1/). Its aggregate and manifest must match the full hashes below. Run this package with an isolated, unoptimized interpreter and a new output directory:

```sh
python3 -I -S -B apply.py \
  --basis /absolute/path/to/pinned-d6dd-repository \
  --output /absolute/path/to/new-output \
  --inputs-sha256 0b07a6151c88cd5ef7f37bbabacf9158b24d2a2280fd18e9cb3c5f00b7210783
```

The result is `new-output/candidate`. The first stage is retained at `new-output/materialized/rounding`. The entry checks all package files, the fixed builder and inspector, complete aggregate bodies, private same-name definitions, imports, every target unit, the full inverse reconstruction, and the unchanged 14 compiler limits. Its execution validates source reconstruction; native build and numerical qualification are separate operations.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Basis aggregate | 12,787,170 | `d6dd57239d9544796a242e1319ef930452cc6adea4c12e39c5c5cf2e7a72cc40` |
| Basis manifest | 7,974 | `ef8edff4c0f2a3d39a773216909dd505f9f365c10d604f0e9d700b4f7e827085` |
| Candidate aggregate | 12,796,337 | `98b7b5135d7ca87e59a32f534e253f23ec4077d5d579222cfeaa2156fa9b9fbc` |
| Candidate manifest | 8,025 | `078e994835d256d85093ea3f9698717658fe89057f589682b6d5f063be614197` |
| Observed native ELF | 14,725,120 | `1f021ecabac61cd53a16717b9b7b70c2a5f0d50bb9da970ccc00d0e419900d8b` |

The candidate contains 3,906 functions in 36 units. Its actual ELF has 32,767 external calls against the unchanged 32,768 limit.

## Executed validation

| Population | Observed result | Complete report |
|---|---|---|
| Two independent cold builds | 74 compiler/link processes; all 40 product pairs equal, with distinct physical files | [two-cold-products.json](reports/two-cold-products.json) |
| Exact portable source reconstruction | Two stages, full source inverse, fixed limits and target unit hashes | [source-reconstruction.json](reports/source-reconstruction.json) |
| Refusal controls | Optimized interpreter, incorrect input index, existing output, and incorrect basis all rejected before writing the candidate | [portable-validation.json](reports/portable-validation.json) |
| Original 12 cross-view cases | 10 pass, 2 fail | [original12.json](reports/original12.json) |
| Additional diagnostic cases | 36 pass, 0 fail | [diagnostic36.json](reports/diagnostic36.json) |
| Original 496 cases | 496 pass | [original496.json](reports/original496.json) |
| Older 68-case population | Positive population passes; four historical control differences retained | [old68.json](reports/old68.json) |

The remaining original cases are `alpha-f64-viewcross-0011` (retained-view history after base mutation) and `alpha-f64-viewcross-0012` (F64 no-grad-view audit). Their exact differences are retained in [original12-differences.json](reports/original12-differences.json). These failures are not removed or reclassified.

## Evidence and scope

[Source publication map](SOURCE_PUBLICATION.json) binds the 14 source files and their immutable Git objects. [Evidence publication map](EVIDENCE_PUBLICATION.json) binds the 12 complete original reports. Historical execution paths and physical identities in those reports describe the observed runs. This package does not include the complete frozen wire archives or a public entry that reruns the entire numerical qualification.

The regression run compared native output with previously frozen reference observations; it did not execute Torch again. Reconstruction does not transfer qualification to another combined source, frontend, compiler, or target. No default frontend is promoted by this package. All 17 global rewrite gates remain HOLD; this is a verified source increment toward the full HIA rewrite.
