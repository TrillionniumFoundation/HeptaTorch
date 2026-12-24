# Combined Hardsigmoid, state assignment and Tensor normalization client

This source package combines the Hardsigmoid inplace client with the two complete Module state-assignment methods and Tensor.softmax / Tensor.log_softmax. Native arithmetic remains in the HIA image `4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747` (16,101,376 bytes).

The materializer reads all 14 parent client files, reverses every original Hardsigmoid client delta to the common parent, reconstructs each independent component, and verifies both component ordering and the complete final client. All final bytes must equal the separately tested integrated client. The original HIA source and native image remain unchanged by this client integration.

## Reproduce

First reconstruct the parent client and native image with the neighboring `hardsigmoid_inplace_r46_v1` package. Then run:

```sh
python3 -I -B -S tools/current_runtime/hardsigmoid_client_integration_r46_v1/run.py \
  --parent-client14 /absolute/path/to/hardsigmoid/client14 \
  --native /absolute/path/to/heptatorch \
  --source-inputs-sha256 THE_SHA256_OF_SOURCE_INPUTS_JSON \
  --output /absolute/fresh/output
```

The public entry executes the unchanged original 200 Tensor-method observations, 80 assignment observations, four ownership observations, and eight post-assignment training observations. Each native worker uses the original Owner observations and a fresh process for complete wire replay. Assignment comparison remains exact across bytes, metadata, identities, effects and errors; the 200 numerical controls keep their original tolerances and returned zero numerical difference in the original run. The frozen references were actually executed with the pinned Torch build.

These are separate populations; their counts do not measure full PyTorch coverage. The Hardsigmoid component's original 208 cases remain a separate gate. This entry does not rerun that population. Cross-dtype normalization, LayerNorm, accelerator support, higher differentiation and other unqualified domains remain outside this package. Default runtime promotion and the full-contract rewrite remain open.

The evidence archive and qualification record are added only after actual public execution and archive restoration succeed.
