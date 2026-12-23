# Complex64/Complex128 global sum — HIA native increment

This package implements untracked global complex sum on the SGD-v2 native source plus the F32 NaN codec client. It changes two complete existing HIA functions and adds one reduction helper. The public reconstruction, cold build and numerical qualification were all executed.

| Property | Qualified value |
| --- | --- |
| Runtime functions / compilation units | 4069 / 43 |
| Actual compiler/linker processes | 43 + 1 |
| Actual external-call relocations | 20642 |
| Native image bytes | 15421440 |
| Native image SHA-256 | 49ab9e8379833156e536be89ad38f345d4a3aec78d2536eba9f9617d331ebf16 |
| Parent source / reconstructed source | 60 / 61 files |
| Client | Exact 14-file codec client, unchanged |
| Resource limits | All 14 original limits unchanged |

## Implementation

**complex_sum_all_r46_v1** traverses logical tensor positions and uses the existing address calculation for offset, strided, transposed and zero-stride views. Real and imaginary lanes are accumulated independently. Empty input produces the typed complex scalar identity. Sum-local NaN handling preserves operand payload and sign, quiets signaling NaNs, and produces the observed invalid-addition NaN sign for opposite infinities.

**complex_component_command_v1** validates and dispatches only the global-sum command to that helper. **complex_command_refusal_v1** allows this exact command to reach the validating dispatch in older entry routes. Both existing functions keep their original ABI and module owner. One verified unused import is replaced by the helper import, retaining the existing 256-function-plus-import module budget. Every other complete function body, ABI and owner is checked. The complete 61-to-60 source inverse and all 14 client files are checked.

## Executed qualification

| Original population | Result on the rebuilt image | Evidence |
| --- | --- | --- |
| Complex global sum 56 | 56/56; parent image 0/56 | Exact layouts/IEEE observations, numeric tolerances, complete owner release, fresh wire replay |
| SGD scalar 64 | 64/64 | Unchanged worker/controller and owner/replay predicates |
| Training 8 | 8/8 | Actual forward/backward; 6640 numeric fields; 208 owner audits; 16 fresh replays |
| Composition 52 | 52/52 | 996 numeric fields; 52 fresh replays |

The 56 cases contain 28 per dtype: 14 exact layout cases, 6 exact IEEE cases and 8 non-dyadic numeric cases. Layouts include scalar, empty, rank up to 64, transpose, offset/stride and broadcasting. Numeric comparisons retain the frozen tolerances. Input metadata and raw bytes are included in each comparison.

The public source entry reconstructs every file, the public build entry compiles every module from scratch, and the public qualification entry runs all four populations. Its image and every one of its 43 object files match the initial qualified build byte for byte. **QUALIFICATION.json** and the retained observation archive bind those actual executions.

The historical 4/56 and 48/56 runs, the duplicate-SSA compilation failure and earlier source-gate failures remain recorded. They are not relabeled as passes.

## Reproduce

First reconstruct the exact parent source with [SGD scalar v2](../sgd_ieee_scalar_r46_v2/README.md) and the exact client with [F32 NaN codec](../f32_nan_codec_r46_v1/README.md). **CONTRACT.json** pins every parent source/client file, compiler, linker, object, native image and Torch build. It includes immutable dependency commit identifiers.

Run on the qualified Linux x86-64 environment with the pinned HIA compiler/linker and Torch oracle. Set PKG to this package, PARENT_SOURCE to the 60-file source root, CLIENT14 to the codec client root, CC and LD to the pinned executables, TORCH_PYTHON to the oracle interpreter, and BASELINE_NATIVE to the SGD-v2 image. All paths must be absolute. Choose a fresh OUT directory.

The immutable source-input digest is:

~~~text
5a9eaf06a4e7e3401fa364faa605f5ec7e8229f46e590ea23a46408b9a91ba67
~~~

~~~sh
python3 -I -B -S "$PKG/reconstruct.py" \
  --parent-source "$PARENT_SOURCE" --parent-client14 "$CLIENT14" \
  --output "$OUT/source" \
  --source-inputs-sha256 5a9eaf06a4e7e3401fa364faa605f5ec7e8229f46e590ea23a46408b9a91ba67

python3 -I -B -S "$PKG/build.py" \
  --source-proof "$OUT/source/actual/SOURCE_PROOF.json" \
  --compiler "$CC" --linker "$LD" --output "$OUT/cold" \
  --source-inputs-sha256 5a9eaf06a4e7e3401fa364faa605f5ec7e8229f46e590ea23a46408b9a91ba67

python3 -I -B -S "$PKG/qualify.py" \
  --source-proof "$OUT/source/actual/SOURCE_PROOF.json" \
  --cold-report "$OUT/cold/actual/REPORT.json" \
  --baseline-native "$BASELINE_NATIVE" --torch-python "$TORCH_PYTHON" \
  --output "$OUT/qualification" \
  --source-inputs-sha256 5a9eaf06a4e7e3401fa364faa605f5ec7e8229f46e590ea23a46408b9a91ba67
~~~

**SOURCE_INPUTS.json** freezes the 30 reconstruction, compilation, test and contract files. **INPUTS.json** covers the complete published package. **unpack_evidence.py --output ABSOLUTE_FRESH_DIRECTORY --inputs-sha256 DIGEST_OF_INPUTS_JSON** verifies the complete package and extracts the retained archive with exact membership and byte checks.

## Evidence scope and remaining work

The archive retains complete fixed-test output directories from the initial final run, the public run and the earlier 4/56 and 48/56 runs, including raw observations, owner tables, wire requests/replies, replay output, stdout/stderr and process receipts. It also retains source and cold-build receipts, requests, complete build manifests and the failed compilation streams. Reconstructable full source copies and object/native binaries are represented by their exact digests and the executed reconstruction/build procedures.

This increment qualifies untracked global sum. Complex autograd, the complete all-axis reduction surface, integration into the later cumulative union and default promotion remain separate work. This package does not mark the full PyTorch rewrite complete; all open contract and system gates remain open.
