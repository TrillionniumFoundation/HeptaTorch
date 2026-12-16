# Integrated 2431 graph regression

This package runs the complete original graph gates on one explicit combined
HIA image: chain2414 plus rank-N rounding, mixed-dtype joins and the legacy F64
trunc signaling-NaN repair. Its source is
`dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d`;
the executable is
`2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2`.

| Population | Original cases | Original backward calls | Original predicates |
| --- | ---: | ---: | --- |
| `chain1032` | 1,032 | 4,128 | Chain construction, full physical graph, gradients, identity, rollback, release; three additional private-ancestor lifetime controls |
| `direct2088` | 2,088 | 8,352 | Direct AsStrided gradients, metadata, full Owner, repeated backward, gradient clear and retained-root controls |
| `layout112` | 112 | 448 | Noncontiguous leaf gradient layouts and complete direct-view predicates |
| `version60` | 60 | 240 | Shared-Version mutation followed by all four original backward observations |

All four original populations passed actual native execution and complete raw
replay on this exact image. `result-v1.json` records 3,292 cases, 13,168 backward
calls, 3,292 clears, 21,096 prefix rollbacks, 18,776 stale handle refusals and
zero actual-Torch differences. Their captured sessions contain 97,766 frames
and 146,608 complete Owner observations. Raw replay consumed 185,539 files
and reconstructed 102,556,435,200 Owner bytes without starting HIA or Torch.
The three additional chain lifetime controls remain outside the original
case and backward totals.

`adapter.py` derives complete pinned original producer and reader files with
checked byte inverses. Only the build-admission function, producer-source
census and imported native module wiring change. Every other complete
function and class definition must remain byte-identical, including the
original `main`, numerical comparisons, physical Owner decoder, identity
checks, geometry, rollback, release and raw frame/CAS reader. The original
fixtures and actual-Torch reference readers are unchanged.

The admission helper binds the complete selected HIA source, the permitted
extension helpers and changed functions, the original chain2414 ancestor
build and every actual native source, object, request, response and tool
snapshot. It admits a fresh integrated build without transferring any
ancestor's numerical result. Each native population is executed again.

## Native execution

Collect the four original actual-Torch references with their original
collectors and pinned private interpreter. Select exactly one complete
population per invocation. There is no diagnostic subset option here.

```sh
python3.12 -I -S -B tests/rankn_extensions_autograd_v1/run.py \
  --population chain1032 \
  --runtime /build/extensions2431/native/heptatorch \
  --build-report /build/extensions2431/build.json \
  --source-sha256 dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d \
  --native-sha256 2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2 \
  --reference /reference/chain1032 \
  --output /new/integrated-chain1032
```

For the other populations use the corresponding `--population`, original
reference directory and fresh output directory. The original detailed
`report.json` retains the original suite's schema and status vocabulary.
Its `build` identifies the actual 2431-function image. The companion
`integration.json` explicitly records the integrated profile, complete
adapter inverses, original report identity and fresh execution counts.
Historical names such as `STRIDED2398_TARGETED` in the original reports name
the preserved gate; they do not identify the image that was executed.

## Complete raw replay

```sh
python3.12 -I -S -B tests/rankn_extensions_autograd_v1/replay.py \
  --population chain1032 \
  --native /new/integrated-chain1032 \
  --runtime /build/extensions2431/native/heptatorch \
  --build-report /build/extensions2431/build.json \
  --source-sha256 dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d \
  --native-sha256 2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2 \
  --reference /reference/chain1032 \
  --output /new/integrated-chain1032-replay
```

The replay executes neither HIA nor Torch. It reconsumes the complete
original wire streams, lossless Owner blocks and numerical records, and
recomputes the original observations with the original comparison functions.
It shares those semantic predicates with the native gate and is not a
second independent numerical oracle. Native failures retain their full
original failure records and require a fresh output directory for a retry.

## Separate protocol controls

`controls.py` executes the complete unchanged `controls()` definition from
`rankn_strided_chained_autograd_fix_v1/native.py` on this integrated image.
It covers version/action/reserved-word and retain-flag precedence, missing
or non-AD parents, depth nine, the older opcode's direct-only admission,
nonleaf gradient getters, and overlapping intermediates. It also releases
the public root and seven intermediate handles in a depth-eight graph,
executes backward through the retained private rows and verifies complete
cleanup. The original gate's assertions and expected counters are unchanged.

```sh
python3.12 -I -S -B tests/rankn_extensions_autograd_v1/controls.py \
  --runtime /build/extensions2431/native/heptatorch \
  --build-report /build/extensions2431/build.json \
  --source-sha256 dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d \
  --native-sha256 2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2 \
  --output /new/integrated-protocol-controls
```

The command immediately replays its complete captured frames and Owner bytes
with the original raw reader and the same unchanged control function. Its
separate receipt records native execution, raw replay and retained source
copies. These controls execute no actual-Torch experiment and contribute no
cases to the four fixed numerical populations above.

This separate focused run also passed. `controls-result-v1.json` records all
original refusals and retained-root assertions, 39 native frames, 49 complete
Owner observations and 34,252,176 Owner bytes reconstructed by raw replay.

These are finite CPU F32 graph regressions. Their scope does not add other
dtypes, arbitrary mixed-operation graphs, retained nonleaf gradients,
higher derivatives, graph allocator exhaustion or full PyTorch acceptance.
The combined image does not become the default runtime through this gate.

The existing Current35 training source contract still rejects this 2431 image:
its private-base validation closure reaches `tversion`, `terror` and the
writing `putw` helper. The original read-only allowlist is preserved. That
separate source condition and fresh training/optimizer execution must pass
on the read-only validation successor before Current35 can be claimed.
