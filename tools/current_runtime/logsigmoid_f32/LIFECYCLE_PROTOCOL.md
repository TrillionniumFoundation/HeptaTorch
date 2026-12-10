# LogSigmoid saved-data release protocol correction

The first actual lifecycle run rejected a correct native result because the
previous driver expected status 6 after saved tensors had been released. The
original HIA protocol uses status 10 for this condition. The unchanged
`history_original_partial_check_node` reads the node's released marker at
offset 328 and calls `terror(10)`. The original dropout identity observers also
classify a released saved tensor as 10.

The failing native frame returned value 10 with the complete four-word payload
`(10, 0, 0, 71)`. Its original error and process streams are retained under the
`supervised-v1` execution directory. This was a driver failure; the candidate
source and ELF did not need modification.

## Two distinct public protocol paths

| Request | Actual contract after saved-data release |
| --- | --- |
| Opcode 29, atomic backward | Status 10, with every Owner byte unchanged |
| Opcode 58, explicit backward engine | Value 10 and the complete engine diagnostic payload; internal epoch and workspace progress may change while public tensors and gradients remain unchanged |

The old driver also required the whole Owner to remain unchanged after opcode
58. That requirement incorrectly applied the atomic transaction contract to
the engine interface. A fresh actual probe checked both interfaces for dense,
overlapping and empty tensors. All three cases matched the fixed Torch
reference: a second default backward was refused, root-gradient values and
public gradient metadata stayed unchanged, and the opcode-29 refusal preserved
the complete Owner. The opcode-58 observations retained internal engine
progress, as the existing implementation specifies.

`probe_saved_free.py` reproduces this bounded diagnostic with both complete
cold-build receipts, the original source inverse, all eleven reference checks,
and before/after capture of all 12,567 installed reference members. Its status
is `PASS_ACTUAL_SAVED_FREE_PROTOCOL_PROBE_ONLY`; it does not replace the complete
lifecycle or numerical matrices.

## Complete derived gates

`qualify_lifecycle_v3.py` retains all 29 lifecycle/dtype cases and the actual
forward allocation-failure/recovery case. Its only changed function is
`extra_lifetime`. Each saved-free case now requires both protocol paths,
complete atomic Owner rollback, the exact engine value and diagnostic payload,
unchanged complete root cotangents and public gradient metadata, and unchanged
source/seed storage and source/seed/output metadata. The original lifecycle
and allocation functions remain byte-identical.

`read_lifecycle_v3.py` binds the corrected complete qualifier and replays all
of its native requests, numerical predicates and original Owner bytes. It
retains the original shared physical reader. `make_spec_v3.py` changes only
which lifecycle qualifier is selected; the main and backward-resource roles,
supervisor, deadlines and expected denominators remain unchanged.

`lifecycle-protocol-v3-derivation.json` records every replacement and both full
file hashes. The independent source verifier recovers all three original files
byte for byte and checks that only the declared definitions changed:

```sh
python3 -I -S -B \
  tools/current_runtime/logsigmoid_f32/verify_lifecycle_protocol_v3.py
```

The complete original 2,376-case numerical observer, input corpus and finite,
NaN, infinity, signed-zero and metadata predicates remain unchanged. The native
source remains `f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864`
and both cold ELF images remain
`c3cf04c1670c1de8babe8e0a6b0bf2be2a16ce56fdd635987d4a6591d1af3527`.

## Execution status

The original actual main run passed all 2,376 cases and 1,192 first backwards.
The fresh supervised-v3 execution subsequently passed the complete lifecycle,
forward allocation, backward allocation, and supervised main matrices. All
three independent saved-reference and physical readers also passed. Their
complete execution identities and scopes are recorded in RESULTS_V3.md.

The earlier supervised-v1 and supervised-v2 failures remain failed records.
The v2 run reached the next original fixture and exposed a separate protocol
error: an unknown unary selector returns status 4, while status 7 identifies a
recognized operation with an unsupported dtype. The old negative request used
65551, which is also now the valid Softsign selector in the combined candidate.
The v3 fixture uses the explicitly unknown UINT64_MAX selector, requires status
4, and retains the complete Owner rollback check after its valid LogSigmoid
prefix. It preserves the original case count and every numerical predicate.

Both corrections are included in the complete inverse from v3 back to the
original v1 files. The intermediate v2 files and inverse remain available for
audit. No native HIA or ELF byte changed to obtain these results. This bounded
LogSigmoid qualification does not grant combined-image qualification or full
PyTorch compatibility.
