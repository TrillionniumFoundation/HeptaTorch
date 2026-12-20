# Python shape-view integration: complete original failures

The second frozen 68-case execution passes 53 cases and fails 15 on the exact
`c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf` native image.
The failing cases compose F32 `cumsum`, `cumprod`, or a zero-containing
`cumprod` with each of `permute`, `unsqueeze`, `squeeze`, `reshape`, and
inferred `view`. Native backward returns success but the source gradient is
zero. The expected gradients are nonzero and are retained in the unchanged
runner. Ordinary leaf and multiplication graphs pass all five weighted-view
gradient cases, including retained repeated backward.

The first complete execution was 47/68. Its six additional failures came
from empty axis payloads: generic scalar permutation and empty squeeze-axis
lists need a valid body offset even when the payload has zero bytes. The
successor Python candidate fixes that encoding. Both executed source sets,
both complete reports, and every original request/response are preserved.
The runner is unchanged between these two executions.

## Candidate and remaining implementation work

The archived candidate adds `permute`, `unsqueeze`, `squeeze`, and `reshape`,
and extends `view` with native `-1` shape inference. Tensor arithmetic,
aliasing, copies, differentiation, and storage ownership execute in HIA.
Python validates and packs shape metadata. The full byte inverse restores
the published 24,411-byte `_tensor.py`; six functions are added, only the
existing `Tensor.view` body changes, and 82 existing bodies are unchanged.
This packet preserves the candidate without replacing the active binding.

Source tracing identifies the mixed-graph dispatch gap: standalone
`backward_command` recognizes scan nodes 63320/63321, while the generic
`partial_apply_node` chain does not yet compute their per-node contributions.
The generic engine consequently publishes its zero-initialized edge buffer.
The required native successor must integrate scan VJPs with the existing
edge workspace, Saved-version checks, gradient accumulation, graph retention,
and release lifecycle. A direct standalone scan-backward call inside an
active generic traversal would violate that lifecycle.

The supported positive cases cover F32/F64/I64/bool aliases, ranks 2, 5, 63
and 64, scalar and empty aliases, ownership after source release, native
reshape alias/copy behavior, strided values, exact floating payload bits,
and caller validation. Reshape/inferred view still use the rank-at-most-four
native protocol. General tracked-F64 view/reshape support and general
rank-N reshape remain separate open contracts. Earlier exploratory calls
to command 211 with F32/F64 are preserved as failed probes: its source
admits half/bfloat16, so those refusals do not establish a command-211 defect.

## Complete custody and independent readback

The six archive parts reconstruct a 282,041-byte gzip archive, SHA256
`627a3deedfb92676d718d7df8036732f26f9675670e337497f57144a37e9d80f`.
It contains all 1,394 original files and 2,841,968 bytes: three exploratory
probe runs, two complete 68-case executions, their exact sources and control
streams, the full baseline/candidate sources, and the interrupted first
packing attempt. Each original has its exact byte count, mode and SHA256.

The independent reader restores every original and checks all 3,472 complete
frame pairs, including 79 native refusals. Of the 226 native processes,
126 passing cases close with exit zero and matching before/after image pins.
The other 100 diagnostic cases record their failure and are then terminated
by the test context with SIGTERM. Their post-exit image pin is absent; the
reader records that absence explicitly. All 226 have matching attempted and
completed frame counts, no leftover request/response bytes, and no cleanup
errors. Diagnostic failures remain failures.

The first reader incorrectly required clean EOF for every failed diagnostic;
its source and observed exit-one record are retained under `reader-attempts`.
The next reader also incorrectly used the response envelope magic for
requests; its complete source, request, stderr and exit-one record are kept
under `readback-v2`. The final reader distinguishes `HTOWNR01` requests from
`HTOWNS01` responses and checks lifecycle against each original case result.
Its actual exit-zero request, source, complete streams and terminal are under
`readback-v3`; `complete-readback.json` records the finite custody result.
These reader corrections change neither native observations nor test oracles.

Run the pure reader from this directory with a fresh output path:

```sh
python3 -I -S -B restore.py \
  --index-sha256 2c49c5b1743e922c73493fb1a70e9db5ebbbf0aea99b844cdabe83718a70ad6f \
  --output /tmp/heptatorch-shape-originals
```

The recovered `candidate/tests/python_shape_views_v1/run_native.py` is the
complete frozen 68-case runner. It accepts `--binary`, `--sha256`, `--output`,
and optional `--bindings`; point `--bindings` to the recovered
`candidate/bindings/python` directory to reproduce this candidate. Use a new
output directory and the complete identity of the executable being tested.

The complete PyTorch compatibility ledger remains HOLD. This packet closes
the original-record custody task and fixes a Python encoding error; it does
not qualify the mixed-scan gradient path or promote the public runtime.
