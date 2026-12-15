# Shared-leaf and branching typed backward regression

```sh
python3 -I -S -B tests/typed_backward_branching_v1/run.py \
  --binary /fresh/build/heptatorch --output /fresh/branching-results
```

Twelve scenarios combine Half/BFloat16, ranks 5/17/64, and either two independent
branches or a shared intermediate parent. Their individually contiguous views
overlap in the ultimate leaf. Left seeds use an offset and noncontiguous strides;
right seeds use an offset and a zero stride.

Each scenario runs seven backwards through both branches, publishes and
republishes the real leaf gradient, clears and rebinds it while the old gradient
stays public, drops public leaf/intermediate handles, releases one branch and
continues through the surviving private parent path. Both public gradients
survive release of the graph. Final release must reclaim all non-arena objects.
The original arena reader proves every remaining persistent descriptor page's
complete Storage/Hold identity; arbitrary retained objects are not excluded.

Checks compare complete public data and metadata with an independent exact
quarter-unit scatter/add model. They inspect each descriptor, actual parent and
incarnation, leaf ViewInfo count, Storage/Version references, gradient binding
and all eight ownership tables. Nine late-failure transactions per case require
byte-for-byte complete Owner rollback. A wrong-shape seed must leave an already
published gradient unchanged.

For a fresh actual PyTorch reference:

```sh
python3 -I -S -B tests/typed_backward_branching_v1/run.py \
  --binary /fresh/build/heptatorch --output /fresh/branching-torch-results \
  --torch-python /pinned/torch-env/bin/python --require-torch
```

Actual `torch.as_strided` and `Tensor.backward` run in a separate process.
Every public image, Version, shape/stride and gradient binding is compared at
every step. A supplied interpreter must succeed; reference errors never fall
back to the mathematical model. Torch version metadata, process streams and
complete reference bytes are saved. This focused test does not claim replay of
the original installation-custody gate.

Dependencies are the unchanged SHA-pinned files under
`tests/typed_view_vjp_common_v1/original`: `wire/protocol.py`,
`wire/owner_client.py`, `observer.py` and `arena.py`. `--repository` selects their
root when running outside the checkout. `--case` selects debugging cases;
partial runs record `complete12: false`.

Every native request/response frame, compressed complete Owner observation,
semantic snapshot and final report is retained. Without `--torch-python`, the
status is `PASS_NATIVE_EXACT_BRANCHING_REGRESSION` and
`actual_torch_executed: false`. Actual differential success has status
`PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION`. The original 148-input corpus and
its qualification remain unchanged by these new tests.
