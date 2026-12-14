# Complete rank-N reduction and empty-layout runtime

This profile combines opcode-152 I64 dimension-list reductions with the
empty-output stride correction. Its complete 1,409-function HIA source produces
a Linux x86-64 native executable from 27 freshly compiled objects. Original
Tensor geometry and opcodes 147–151 remain available.

Opcode 152 provides CPU I64 `sum`, `amin` and `amax` over signed dimension lists
at ranks 0–64. Interfaces remain bounded, without gradients or accelerator
execution. The [protocol](../rankn_i64_multi_reduce_v1/PROTOCOL.md) defines the
exact supported domain.

## Complete source composition

[`compose.py`](compose.py) reconstructs both complete components from their
common 1394 source and combines their disjoint changes. Whole-source inverses
recover the complete 1394, 1396 and 1407 sources byte for byte. All 1,392
unchanged common functions and all 15 added component functions retain their
original bytes.

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c` |
| Native executable | `c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5` |

## Fresh execution in this publication

All 27 objects were rebuilt in a new directory. All 28 compiler/linker processes
completed successfully, without object reuse. The executable matches the fixed
1409 image byte for byte. The [fresh build receipt](evidence/fresh-cold-build.json)
records the actual inputs, objects, processes and linked bytes.

| Gate on the fresh image | Actual result |
| --- | --- |
| Opcode 152 protocol and allocation controls | 66 frames, 53 expected rejected transactions, four late failures, two actual allocation refusals |
| Recovery after allocation refusal | A subsequent small operation succeeds in the same process; large-request recovery is not claimed |
| Independent control replay | All 66 frames and 37,048,272 complete rollback bytes verified |
| Finite inherited coexistence | 423 frames, 1,494 checks, three baseline/successor sessions |
| Independent coexistence replay | All frames and 59,417,040 rollback bytes verified |

The controls use the unchanged opcode-152 producer and separately captured
fixed-Torch reference. Adapters change only admission to the exact complete
1409 source/build; every original assertion and request remains unchanged.
Finite coexistence is not the original 35-group suite. Reports explicitly keep
`original_full35_executed: false`.

Earlier two-cold receipts remain separate. This publication does not transfer
the independent 1407 numerical matrix qualification to 1409 or claim a new full
matrix run. Complete upstream operator and system contracts remain open.

## Build with one command

```sh
make rankn-runtime RANKN_PROFILE=integrated1409 \
  RANKN_OUTPUT=/absolute/path/to/new-build \
  RANKN_COMPILER=/absolute/path/to/stack-module-compiler \
  RANKN_LINKER=/absolute/path/to/stack-linker-session
```

The [unified entry](../rankn_current/README.md) also supports source-only checks.
Build success is `PASS_NATIVE_BUILD_ONLY`; numerical gates remain separate.

## Restore and replay

The [manifest](evidence/fresh-build-controls-manifest.json) and
[archive](evidence/fresh-build-controls.tar.xz) contain complete fresh build
inputs and outputs, native tools and executable, and all original control and
coexistence streams, Owner observations, receipts and replay results.

```sh
python3 -I -S -B tools/current_runtime/rankn_i64_integrated1409_v1/restore.py \
  --output /absolute/path/to/new-restoration
python3 -I -S -B tests/rankn_i64_multi_reduce/restore.py \
  --output /absolute/path/to/new-multi-restoration
python3 -I -S -B tests/rankn_i64_multi_reduce/controls_replay.py \
  --native /absolute/path/to/new-restoration/controls \
  --reference /absolute/path/to/new-multi-restoration/reference \
  --output /absolute/path/to/new-control-replay.json
python3 -I -S -B tests/rankn_legacy_coexistence/replay.py \
  --directory /absolute/path/to/new-restoration/legacy \
  --output /absolute/path/to/new-legacy-replay.json
```

Restoration verifies every file's path, type, mode, length and digest. Neither
restoration nor replay executes HIA or Torch.
