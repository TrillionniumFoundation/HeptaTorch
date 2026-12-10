# Native F32 GLU source layer

This module adds bounded CPU/F32 GLU forward and first-order backward to the exact frozen 1063-function runtime. Command 3, unary selector 65554, uses a signed dimension word at record offset 24; graph operation 75 records the input dependency. Rank 1 through 4, negative dimensions, even split extents, empty outputs and supported strided views are handled. This source layer is not a complete implementation of the PyTorch GLU schema, higher-order differentiation, GPU kernels or the Python API.

## Implementation

The forward path validates rank, dimension and even extent, then refreshes the input view before allocating its output. It computes output layout from the actual half shape and original input strides, including preserved singleton strides, channels-last layouts and compacted transpose layouts. Each output reads the corresponding two input halves and uses the existing native F32 exponential phase implementation for the sigmoid.

Backward produces contributions in full-input logical C order. It computes each sigmoid from the saved input and applies the original left-associated F32 arithmetic for the two derivatives. The existing incoming-gradient and leaf accumulation machinery owns the result layout and Version behavior. GLU uses only the existing parameter slots at offsets 176 and 184. Its full-C phase helper derives strides without writing descriptor ownership fields.

Four complete existing integration bodies gain GLU membership; the dispatch and backward-dispatch bodies use complete renamed parent aliases. The 14 added functions and six changed original functions yield 1077 functions, with all 1057 other original bodies unchanged. The projector reconstructs and reverses every modified byte and delegates the complete ancestry check to the original 800-function source. Function count is not API coverage.

## Actual source checks

The fixed CPython 3.12 source seal completed in 170.302 seconds with exit 0, both complete EOFs, no timeout and no stderr. It bound 708 complete source inputs. The source SHA256 is `558b438c2e0aded35b5ceb958ed9be39644b9c7294eaf6f5c5f1c4e2761c6671`; the contract SHA256 is `08dd78f8e49c495ec0e3a6860dbf0f28e59f6c1ded91a637ea7cefbae2c3cb4b`.

The local new-layer source checks exercised 49 altered-source cases and obtained 98 production-reader rejections, verified the complete parent byte inverse and checked call/block argument counts for all 14 added bodies. The inherited 111 source checks were not executed by that local check; they remain part of the combined build admission.

The exact read-only HIA phase bodies were interpreted for 1233 nonempty geometries and 4896 comparisons against the frozen generic phase function. All comparisons passed. The saved `phase_model.py` is the original local harness, including its recorded absolute input path, rather than a portable CI command. Its report pins every complete input body. Empty execution is covered separately by the native qualification fixtures, not by this nonempty phase model.

These checks establish source construction and phase-model behavior only. No native GLU numerical qualification or standalone cold build is claimed here. The planned combined candidate with SELU and the inherited view-refresh fixes must obtain its own cold-build and native results.

## Preserved draft and complete records

`evidence/source-only-v2/complete-source-proofs-and-rejected-draft.tar.xz` contains 22 complete files: both sealed aggregate sources and full ancestry proofs, the complete first-draft module sources, its source-seal process records and the original descriptor constructor used to review it. The adjacent manifest pins every member and the archive. Both remote packaging and independent local reading compared every unabridged member byte and SHA256.

The first draft passed source-identity sealing but was rejected by static descriptor review before any native execution: caching C strides at offsets 192 through 216 would overwrite ownership metadata. The current code replaces that cache with read-only stride derivation. The draft is preserved as an implementation finding; it is not reported as a native execution failure. The current source-only directory also retains the actual seal terminal, stdout, process receipt, 49-case local source check and 4896-comparison phase-model report.

The ten fixed-oracle GLU observations are published separately under `../glu_oracle_semantics/evidence/20261210`. They establish observed reference behavior, including full-C Version-0 raw backward results and distinct leaf-gradient Version changes; they grant no qualification to this candidate.
