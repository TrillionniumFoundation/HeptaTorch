# Native explicit materialized as_strided VJP qualification

This suite obtains independent expected values by executing actual official CPU
Torch `2.15.0+cpu`, then executes the HIA native image in a separate process.
The native gate never imports Torch.

## Fixed reference population

`cases.py` contains input recipes only:

- **1,280 supported combinations:** 20 geometries × four floating dtypes × four
  incoming-gradient layouts × four raw-bit patterns.
- **Two exhaustive reduced-precision cases:** a 256×256 transposed view containing
  every one of the 65,536 Half or BF16 words as the incoming gradient.
- **28 declared deferred cases:** seven scope boundaries × four floating dtypes.
  Actual Torch succeeds on these cases; the native gate expects explicit refusal
  with complete Owner rollback. They are not counted as implemented behavior.

Thus the reference has **1,310 successful actual Torch observations**, while the
native numerical component admits **1,282** and explicitly defers **28**.

Geometries cover ranks 0, 1, 2, 3, 4, 5 and 64, nonzero offsets, singleton strides,
gaps, retained transpose/permutation views, empty views and empty inputs.
Incoming layouts include canonical C, gapped, Fortran-style and expanded
zero-stride storage. Raw patterns include positive/negative zero, subnormals,
infinities, signaling/quiet NaNs and payloads, plus deterministic random words.

`reference.py` constructs an actual leaf and `AsStridedBackward0` node for every
record, executes `torch.autograd.grad`, and saves both the raw gradient and its
`.contiguous().clone()` materialization. All raw metadata is observed separately;
no universal raw-gradient Version/view assumption is made. Native output is
compared to the explicit materialization: independent Storage and Version zero,
ordinary noAD Tensor and complete canonical logical/physical bytes.

## Execution

The reference CLI is:

```sh
/path/to/fixed/private/python3.12 -I -B \
  tests/rankn_as_strided_vjp_v1/reference.py --output /fresh/reference
```

For complete installation custody, use
`tests/native_extensions_v2/collect.py --suite as_strided_vjp` with its required
private prefix, copied manifest and output arguments. The standalone collector
truthfully sets its complete-installation custody claim to false; the wrapper
verifies the complete fixed private installation before and after collection.

The native gate is:

```sh
python3 -B tests/rankn_as_strided_vjp_v1/qualify.py \
  --binary /fresh/native/heptatorch \
  --build-report /fresh/native/build.json \
  --reference /fresh/reference \
  --output /fresh/native-vjp-evidence
```

It accepts the direct 1,916-function build or an additive successor containing
the same production module. Every input recipe, case ordering, reference digest,
producer source and native image identity is verified. No case filtering or
rewritten expected tensor values are accepted.

## Native physical checks

The fixed independent Owner reader validates every public metadata field and all
84 descriptor words, exact geometry holds and their ownership, actual Storage
and Version identities, reference counts and the complete live-object population.
For each successful VJP, all source-owned bytes remain unchanged and the output
matches every actual materialized value, including untouched positive-zero
positions. Every input and output is released; stale handles are then rejected.

Additional controls exercise malformed headers and reserved words, invalid
handles, shape/dtype/Storage mismatches, nonfloating dtypes, strict AD leaves,
same-handle incoming aliases, output mutation independence, and survival after
all inputs are released. Late errors after a successful VJP allocation, including
an intervening fill, must restore the complete original Owner byte-for-byte.

Complete Owner bytes are compared during execution. Wire requests/responses and
Owner hashes are retained; this suite does **not** claim an archived raw-Owner
offline replay. The original AD fill cases 36–39, automatic graph integration,
overlap reductions and a full PyTorch rewrite remain explicitly unclosed.

