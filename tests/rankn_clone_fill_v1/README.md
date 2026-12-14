# Fill48 and strict leaf qualification on clone1888

The complete historical reference has been recovered and revalidated: **48 cases, 112 fill calls, and 1,568 complete seventeen-field snapshots**. The original Python checker and all three original JavaScript body/transport/custody validators execute from their complete fixed source. The Python checker output is byte-identical to the historical 29,129-byte result. Both full installation tables are reconstructed and checked against all 12,567 original official payload members. This replays existing evidence; it does not recollect Torch or scan the current private oracle.

The unchanged, independently bound **clone1888** image passes the entire implemented subset and full physical replay:

| Check | Actual result |
| --- | ---: |
| Original cases retained in the scope ledger | 48 |
| Implemented cases actually executed | 43 |
| Fill calls / successes / strict leaf refusals | 107 / 105 / 2 |
| Complete seventeen-field snapshots | 1,458 |
| Stale released-handle refusals with full rollback | 172 |
| Actual native child processes | 43 |
| Complete request/response frames | 1,099 |
| Whole native Owner observations | 1,489 |
| Distinct retained Owner manifests / blocks | 395 / 555 |
| Strict leaf subset, cases 32–35 | 4 cases, 4 calls, 88 snapshots |

Both supervised phases exited with status 0, complete stdout/stderr EOF, empty stderr, and no cleanup or surviving-descendant error. Native execution took approximately 7.28 seconds and replay 4.57 seconds. Replay independently reconstructs every request and consumes all frames, all Owner observations, all manifests, and every compressed block.

These results do **not** qualify the five held cases, full autograd, a Python Tensor-object interface, Python scalar conversion, or a complete PyTorch rewrite.

## Implemented and held domains

Cases 0–31 retain all six original dtypes, rank 0 through 64, offsets, gaps, nonzero and zero-stride overlap, repeated fills, and empty tensors with zero physical Storage or offsets beyond Storage. All three original fill steps run for each case. Successful empty and repeated fills must still advance the shared Version once.

Cases 32–35 are the complete original strict **F32/F64 nonview leaf** subset. The no-grad-disabled requests refuse with status 5 and preserve every Owner byte, pointer, and extent. The no-grad-enabled requests change only addressed bytes and the shared Version, retaining the leaf flag and detached aliases. The decoder checks all 84 descriptor words and every original Storage, Version, geometry, reference-count, and population invariant. Three explicit source-span changes admit only an optional requires-grad bit on a floating nonview descriptor with no operation or history. Their inverse reproduces the complete original reader. Observed Owner bytes are never rewritten or sanitized.

Cases 40, 41, and 43–47 run at the declared **encoded destination-word boundary**. The harness independently encodes the original scalar inputs, including Half overflow to infinity and BF16 rounding. Observed output words are never runtime inputs. This does not implement a Python scalar converter in HIA.

The entire original ledger preserves five **HOLD** records, including their original outcomes:

- Cases 36–39: autograd views with `AsStridedBackward0`. Their autograd history and view behavior are not implemented.
- Case 42: positive int64 Python scalar overflow before wire encoding. The encoded word cannot distinguish that invalid positive scalar from a valid negative int64 bit pattern.

No held record counts as a native success or refusal.

## Closure acknowledgment contract

The closure ancestor `tensor_rankn_fill_v1` specifies successful response `[163, 0, 1, 0]`: **scalar acknowledgment 1**, without allocating, retaining, or publishing another Tensor handle. Its complete original README and scope are retained under `abi_inputs/`:

- README Git blob: `6fb9b3e54cc6e52b29371e96a99ad78a84a86e76`
- Scope Git blob: `08f1ff5af001083584597e68432fec0580529d8c`

The common image relocates this route to **201**, preserving its acknowledgment contract. The separate float-development ancestor `rankn_fill_v1` also used opcode 163 but returned a public handle. That separate contract does not apply here.

The gate requires exact wire success `[201, 0, 1, 0]`. It maps the original Torch `return_is_input` observation to retained input identity and the complete physical Owner delta: only addressed Storage bytes and the existing Version word may change. No Tensor descriptor, handle, public count, ownership edge, geometry, or control tensor may be created, retained, replaced, or released by fill. It does not fabricate a native handle result.

Ordinary detached aliases use 147/action 6. Strict leaf operations use opcode 202 actions 1–5. Before native calls, all **240** construction, alias, clone, fill, and strict-leaf request recipes are checked byte-for-byte with the independent original wire encoder.

## Observation and lifetime gates

Each case creates the input from the original recipe, an independent preserve-format control clone, and two detached aliases. All original before/after, after-all-fills, and surviving-tensor release snapshots are compared across all seventeen fields. Query/read results also bind the actual Tensor, Storage, Version, geometry, and complete logical bytes.

For a successful fill, an independent Cartesian-address calculation determines the permitted writes. The complete Owner must equal its prior bytes after only those writes and one Version increment; physical gaps remain untouched. Refused fills and stale handles preserve the entire committed Owner.

The exact original four-object release order runs for every case. Remaining aliases keep data and Version with exact reference counts, the control stays independent, released handles refuse access, and the final population has no live Tensor, data Storage, Version, or private geometry. Original Python wrapper-lifetime observations are compared with native handle/owner lifetime; native Python weak-reference objects are not claimed.

## Build identity

The complete original cold-build reader binds the explicit clone profile and its whole common1877 inverse. Every bound file is recorded. Parent numerical acceptance is not transferred.

- Functions / object units: **1888 / 35**
- Source SHA256: `2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a`
- Native SHA256: `d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d`
- Profile SHA256: `8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2`
- Reader SHA256: `c7f53ca67983c8e98dae7d6209d30b07037b9bfb1d5797f86c9650051156ba44`

## Commands

From the repository root, use fresh output directories:

~~~sh
python3 -I -S -B tests/rankn_clone_fill_v1/reference.py prepare \
  --output builds/fill1888-reference

python3 -I -S -B tests/rankn_clone_fill_v1/reference.py verify \
  --reference builds/fill1888-reference

python3 -I -S -B tests/rankn_clone_fill_v1/matrix.py \
  --binary builds/clone1888-boolfix-cold2/native/heptatorch \
  --build-report builds/clone1888-boolfix-cold2/native/build.json \
  --reference builds/fill1888-reference \
  --output builds/fill1888-matrix
~~~

`matrix.py` supervises native and replay sequentially; neither imports Torch. Reference replay also requires Node for the unchanged historical JavaScript validators and records actual Python/Node executable identities and full process streams.

The retained local run used `/tmp/heptatorch-fill1888/reference-r1` and `/tmp/heptatorch-fill1888/matrix-r3`. These paths are execution evidence, not required locations for a fresh CI run.

## Preserved failed attempts and raw evidence

`matrix-r1` failed at the first detached-alias call because the new harness used the wrong ordinary action; the fixed ABI is 147/action 6.

`matrix-r2` failed at a new handle-return assertion after receiving the correct closure acknowledgment 1. Reviewing the complete original contract established the distinction between the two original fill routes, and the harness was corrected.

Both attempts retain executed producer files, requests/responses, complete Owner reads, stderr, process receipts, and failures. No production source or native image changed for either correction.

`archive.py` writes streaming xz containing the whole reference/custody replay, every successful/failed run original, the complete selected cold build, every bound build input, and this source directory. The manifest records every filename, byte extent, SHA256, and mode. Every member is read back and every live original rehashed. Private installation binaries and the original wheel are not duplicated.
