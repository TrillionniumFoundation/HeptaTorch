# Bool bitwise_not on current3434

This HIA layer implements the Bool case of the existing public command `157 / version 1 / action 4`. The original command validates all reserved words and the generation-bearing Tensor handle. The new dispatch calls the existing out-of-place logical-not allocation, layout and fill code for a Bool operand. It retains the entire old I64 unary implementation under a declaration-only alias for every other path.

The exact parent is current3434 (11274792 bytes, SHA-256 `28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718`). The composed source contains 3435 functions (11275915 bytes, SHA-256 `b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72`). All 3433 other original function bodies remain identical. The full parent can be recovered by removing the final alias and restoring the original target. The 241 complete reachable dependencies are pinned in source-lock.json. The wrapper itself is the exact earlier 1101-byte HIA implementation; this layer checks it against the current3434 dependencies and preserves the current3434 source separately.

## Build input

Run the composer on the whole current3434 aggregate already emitted by the current3434 producer:

```bash
python3 -I -S -B tools/current_runtime/bool_not3435_v1/compose.py \\
  --parent /path/to/current3434/aggregate.hepta \\
  --output /fresh/bool-not3435-source
```

The source lock binds the entire parent, wrapper, alias and result. The hosted source review has executed the complete source parse, every reachable function's block and SSA bounds, original caller checks, complete inverse, and the whole source call graph comparison. The original nine external-call names and arities remain unchanged; the added unary dependency closure is entirely internal. The Python composer is supplied for the build path and has not been executed in this hosted environment.

## Public source trajectory

The frozen preparation under `reports/bool_not3435_v1/public-source-v1/` contains the original source VM, transactional Session, limits, initialization, complete-state delta recorder and final empty-Owner reader. The planned 25 commands create a rank5 transposed Bool Tensor with nonzero offset and noncanonical byte values through public147, invoke public157, read all query fields and output bytes, check independent Storage and unchanged input, exercise I64 complement at signed extremes, refuse malformed/unsupported requests, release all tensors and audit the final Owner.

The capture adds only Bool/I64 element widths to the existing full84-word descriptor and Tensor/Storage/Version/geometry reader. No Owner snapshot is provided to execution, and no source instruction, retry, response or scratch budget is increased. The first 25-command source execution completed all numerical and refusal checks, then failed the independent final empty-Owner reader because the test used147/action4 (copy) as release. It is retained whole under public-source-v1/actual-first-run.json. The original command actually releases with147/action5. The corrected public-source-v2 preparation changes only those five command action numbers and keeps the HIA aggregate unchanged. The corrected execution passed all 25 public commands, 26 original entry attempts including one capacity retry, 3 atomic refusals and the final complete empty-Owner census. The full 1,210,932-byte actual report is retained under public-source-v2/actual-report.json. A separate pure data reader reconstructed all 15 complete states and checked every original request, response, trial, observation and final census without executing the HIA VM again.

Native cold builds and comparison against the pinned Torch process remain pending for this exact 3435 image. Earlier image results do not qualify this new image or the full PyTorch API.
