# Original F64 view qualification on V30

This package runs the unchanged original F64 view population on the V30 image
`374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93`
and source `372fbff2a251633be2d34751c8011e9485ceb75e794ef503aeae8060a4337751`.

All 1,175 original sessions executed: 1,174 passed and one failed. All 1,124
tensor cases, 44 owner controls, three alias chains and three allocation
controls passed. The run records 55,508 frames, 391,712 checks, 30,166 owner
reads and six mapping reads. A separate process independently replayed all
1,175 complete result dictionaries exactly.

The remaining failure is the unchanged Half/BF16 direct-view refusal assertion
in packet-controls. The current runtime accepts those operations. The original
assertion, failure, traceback and raw records remain present.

The separate frozen 19-slot protocol migration passes: 102 frames, 728 checks,
87 owner snapshots and four mapping snapshots. Its partition is 14 unchanged
refusals, two registered convolution dtype refusals, two accepted Half/BF16
direct views and one accepted F64 requires-grad typed factory. These five
changed outcomes retain complete frozen actual-Torch, descriptor, ownership,
mutation, lifetime and rollback comparisons.

## Reproduction

`run.py` changes exactly five product bindings from the published R43
controller; `run_protocol19.py` changes two product hashes. Both complete
byte inverses are included. Original fixtures, comparisons, ownership
predicates and strict reference readers stay unchanged.

The complete consumer namespace, original output and strict reference
installations are required external inputs. Their exact paths and identities
are recorded in the full reports. No new Torch execution is claimed.
Provide a V30 target containing the five files listed in `target-index.json`:

```sh
python3 -I -S -B run.py --consumer "$HT_CONSUMER" --target "$HT_V30_TARGET" --original-output "$HT_ORIGINAL_OUTPUT" --output "$HT_F64_OUTPUT" --phase execute
python3 -I -S -B run.py --consumer "$HT_CONSUMER" --target "$HT_V30_TARGET" --original-output "$HT_ORIGINAL_OUTPUT" --output "$HT_F64_OUTPUT" --phase replay
```

Reassemble and verify every fresh evidence payload without executing native
or Torch code:

```sh
python3 -I -S -B restore_volumes.py --output "$HT_F64_ARCHIVE"
python3 -I -S -B restore_evidence.py --archive "$HT_F64_ARCHIVE" --sha256 fa814f6d31c86b4548b67d274b587c674f67f5c00c965e2619959de9aaa72db6
```

The archive preserves 17,661 paths and 102,198,979 payload bytes using 12,111
unique content blobs. Every blob and original path was read back. Source33,
the complete original35 gate and default promotion remain open. The original
suite retains its one failure.

## Actual executions

| Operation | Durable job |
| --- | --- |
| Exact V30 product binding | 1a2a20f4b00-d253-118a0 |
| Original 1,175 native sessions | 1a2a20f8018-d253-118a5 |
| Independent complete replay | 1a2a21216bf-d253-118e0 |
| Protocol19 native and replay | 1a2a213ccd3-d253-1190c |
| Complete archive and readback | 1a2a217bec8-d253-1196a |

All terminated with exit zero and complete durable streams. The original
controller records observed results; successful process termination does
not relabel its failed original assertion.
