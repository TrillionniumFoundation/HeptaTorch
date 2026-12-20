# Public F64 view matmul source build

This entry composes the integrated scan/view lifecycle runtime, tracked F64
permutation views, binary operations through those views, bounded tracked
`as_strided` views, and matrix multiplication through those views. Tensor
arithmetic and differentiation execute in HIA. Python checks source composition,
supervises native tools, and supplies independent reference expectations.

## Build and reproduce

From the repository root, select the completed 3924-function basis directory
and its complete HIA aggregate. Both inputs retain their exact original pins
in `profile.json`.

```sh
make -f Makefile \
  -f tools/current_runtime/f64_matmul_public_v1/Makefile.inc \
  native-f64-matmul-reproduce \
  HT_F64_MATMUL_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_MATMUL_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_MATMUL_OUTPUT=/absolute/path/to/new-output \
  HT_F64_MATMUL_PYTHON=python3 \
  HT_F64_MATMUL_WORKERS=4
```

The output directory must be new. `native-f64-matmul-build` performs the same
source chain and two fresh native builds without the numerical matrices.
The explicit Makefile include selects this candidate. `native-current-build`
continues to select its separately qualified 3844 entry.

The entry pins all 182 repository source inputs and checks them before and after
execution. Five source stages retain complete function inverses and the original
compiler limits. Each native build compiles all 31 units and links a new image;
the pair uses 64 original tool processes with no object reuse. Pair readback
compares all 34 native products and both complete link requests. Source and
numerical phases retain 1200-second budgets. Each native phase retains the
original 1200-second total, 120-second per-tool limit, and 60-second cleanup budget.

## Completed execution

The public invocation completed in 142.921012717 seconds with exit 0, zero
stderr, and all 14 phases successful. Both fresh builds produced the identical
13,774,848-byte image:

`393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91`

The full HIA aggregate contains 3949 functions and 12,998,619 bytes:

`c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52`

The reachable runtime contains 3745 functions and 11,857,640 bytes:

`717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b`

All six matrices executed on the newly built first image:

| Matrix | Actual result |
| --- | ---: |
| F64 view matmul forward, gradients and lifetime controls | 18 / 18 |
| F64 strided gradients and refusal controls | 16 / 16 |
| F64 permutation gradients | 8 / 8 |
| Binary permutation gradients | 9 / 9 |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle matrix | 52 / 52 |
| Total | 363 / 363 |

The 18 matmul cases use independent coordinate contractions and Jacobian
expectations. They cover left and right views, both views, overlapping and
zero-stride views, shared parents, one view used twice, vector/matrix cases,
batch broadcasting, rank four, empty rows, retained gradients, stale Saved
versions, same-frame rollback and freed-graph retries. Their expectations
were frozen before the original baseline failure and HIA implementation.

Reports in `evidence/actual-public-3936-v1/reports` retain source admission,
both builds, exact pair readback, process receipts, and all numerical results.
The earlier [strided public entry](../f64_strided_public_v1/) retains its own
separate source, native outputs and execution records.

## Complete original records

The base64 parts preserve the exact original gzip container. It contains
3418 original files totaling 320720539 bytes, including the actual
public command, all frozen source inputs, five prepared source stages, both
complete native builds and every numerical request and response.
The compressed container is 52115247 bytes with SHA-256:

`2141fb92d4b22e787887b86e6860ce724213650c3ab5331275c28f602c4caa2e`

Verify every original byte and mode without running native code:

```sh
python3 -I -S -B tools/current_runtime/f64_matmul_public_v1/verify_archives.py
```

Add `--restore /absolute/path/to/new-restore` to recover the complete records.
Restored files have new physical identities; restoration itself does not
qualify a new execution.

## Remaining scope

The admitted F64 view path uses dense tracked leaf parents, ranks through four,
and at most 256 parent and view elements. View addresses stay within the
parent's logical address set. Overlap accumulates gradients in view order;
unselected parent positions receive zero. Saved, retain, lifetime, rollback
and capacity checks remain active.

The 52-case matrix retains three clean-refusal controls for unsupported
derived-view activation. Nested/non-leaf view parents, late activation
semantics, larger dimensions and complete PyTorch API, device and distributed
parity remain separate implementation work. The full acceptance gates remain
HOLD, and this entry does not promote the default runtime.
