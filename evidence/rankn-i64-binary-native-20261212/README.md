# Native rank-N I64 broadcast arithmetic

The [1365-function HIA candidate](../../tools/current_runtime/rankn_i64_binary_v1/README.md)
adds rank-0-to-64 I64 `add`, `sub` and `mul` with right-aligned broadcasting,
wrapping integer arithmetic, fresh result ownership and complete transactional
failure. The versioned 149 interface explicitly produces C-contiguous output.
It does not claim PyTorch's default output-stride policy.

## Actual implementation and execution

| Check | Actual result |
| --- | --- |
| Complete native cold build | 26 fresh objects; 5,849,088-byte executable |
| Independent pinned Torch fixtures | 2,401 pairs / 7,203 requested operations |
| Native execution | 7,599 frames; 78 clean native processes |
| Lifecycle and transaction controls | Eight alias lifecycles, three positive local-reference chains, eight late failures |
| Real allocation failure | 128 MiB broadcast output refused under an observed 56 MiB process limit; all three small operations recover |
| Complete native rollback comparison | 254,444,736 Owner bytes |
| Default Torch stride differences | 4,602 successful reference outputs differ from the explicit C-contiguous contract; all differences retained |

Source SHA-256:
`2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4`.
Executed ELF SHA-256:
`5cb37c7ffb1eac55cf3bc20ab21642ac51b2ff1a81193ddeb2fce136c3cfac63`.

The [independent qualifier, full records and replay](../../tests/rankn_i64_binary/README.md)
retain the original default Torch result metadata alongside the explicitly
contiguous result. The implementation reuses both published checked broadcast
helpers unchanged. The initial partition failure at the existing 16-parameter
limit and preliminary test-side resource assumptions remain disclosed; neither
the tool limits nor the expected numerical results were weakened.

## Re-executed inherited behavior

The new 1365 image independently passed all 1,656 original bounded Tensor
cases, 25,019 frames and 35,123 physical Owner observations. This rerun used
the unchanged matrix controller and independent reference; its actual receipt
is `tensor-regression.json`.

The fixed 1317 baseline, new legacy-only process and new mixed legacy/rank-N
process also passed 423 frames and 1,494 assertions. All 18 shared numerical
observations matched. Independent replay rechecked all frames and 85 complete
rollback observations, totaling 59,417,040 Owner bytes. Those actual new-image
receipts are `legacy-regression.json` and `legacy-replay.json`.

The larger inherited regression directories were retained during execution
and are not duplicated in this small supplement; the original controllers
and published complete reference regenerate them. The primary new binary
qualification's complete raw evidence is included in its test package.

Default TensorIterator layout, mixed dtypes, floating-point arithmetic,
autograd, in-place/out variants and complete original35/PyTorch contracts
remain separate work. The default-layout discrepancy is being addressed in
a separate successor without redefining this fixed 149 contract.
