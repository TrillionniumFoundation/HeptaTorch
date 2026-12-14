# Native scalar204 qualification

`cases.py` contains inputs only. It covers the six destination dtypes, Bool/Int64/binary64 scalar kinds, empty/singleton/three-element destinations, rounding boundaries, signed zero, subnormals, infinities, NaN payloads, integer endpoints, finite overflow, and deterministic samples. Layout cases add scalar offsets, gaps, transpose, overlap, empty nonzero offset, and rank-64 shapes. A separate actual-Torch process produces all expected results.

The fixed population contains 435 scalars across six dtypes and three element counts: 7,830 standard cases plus 630 layout cases, or 8,460 reference records. The native gate performs 7,830 conversion observations and 8,460 fill calls before its additional controls. The scalar population retains every original input and adds 48 exact signed-Int64 rounding-boundary neighbors that distinguish direct Float32 conversion from the singleton reduced-float path through Float64. These are declared case counts, not a passing qualification result.

## Actual reference

```
/absolute/path/to/verified/python -I -B \
  tests/scalar_float_fill_v1/reference.py \
  --output /absolute/path/to/fresh-reference
```

Use the independently verified official CPU Torch 2.15.0 interpreter. This collector records Python/Torch identity and source hashes but does not itself prove complete official wheel or interpreter custody. The integration runner establishes that separately and checks installation files before and after collection.

The collector selects AVX2 before importing Torch, fixes one thread, and records every original input, success/refusal, exact physical storage, logical result bytes, returned-object identity, and Version delta. Failed conversion must preserve storage and Version. The collector never executes the native image.

## Native gate

```
python3 -I -S -B tests/scalar_float_fill_v1/qualify.py \
  --binary /absolute/path/to/build/native/heptatorch \
  --build-report /absolute/path/to/build/native/build.json \
  --reference /absolute/path/to/fresh-reference \
  --output /absolute/path/to/fresh-native-evidence
```

The gate imports no Torch. It verifies the complete reference population and collector hashes, checks the fresh build and executable identity, then sends actual binary requests to one persistent native process. Standard cases exercise pure conversion and fill. Layout cases compare complete physical storage, including gaps and overlap, and logical bytes.

The fixed-hash transport and physical reader preserve all 84 descriptor-word checks and inherited ownership, object population, geometry, and Version predicates. The gate reads the complete actual child Owner before and after operations. Successful fill may change only independently observed storage bytes and one increment of the existing Version; all other Owner bytes must match. Refusal and pure conversion preserve every Owner byte. Reads are logged by complete length and SHA256; no raw Owner archive or offline Owner replay is claimed.

Controls cover malformed kinds and Bool words, unsupported dtypes, version/action/reserved fields, invalid no-grad options, stale handles, strict leaf refusal, no-grad leaf success and overflow, and a transaction that first fills successfully and then overflows. The last case must roll back all data and Version changes with no partial response. Wire requests/responses, per-frame checks, reference observations, and reports are retained. Failures preserve partial traffic and tracebacks in separate fresh directories.

Qualified scope is the explicit tagged conversion and fill cases. Original differentiable Half/BFloat16 view-fill cases 36–39 remain HOLD. General autograd, higher derivatives, CUDA, other dtypes, and full PyTorch rewrite completion remain unclaimed.
