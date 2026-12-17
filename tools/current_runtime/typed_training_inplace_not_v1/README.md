# Typed training and in-place logical-not

This join preserves the complete 2914-function typed-training source, including its corrected Half/BFloat16 leaf and retained-gradient layouts, and adds opcode 60028 from the complete original in-place mutation composers. The public command wrapper is the only changed parent function. All 2913 other original functions remain byte-identical, and the entire old command is retained under its original-domain fallback.

The 11 added functions preserve Bool/I64 logical_not_ and bitwise_not_, floating logical_not_, whole descriptor validation for gradient-bearing floating operands, overlap checks, all-address preflight, and one shared Version increment. The complete original four composition stages are used. The lookup composer's only source specialization changes the strict expected function counts from 2788/2789 to 2924/2925; its full original inverse is recorded.

Actual source validation produced 2925 functions, 33239 blocks and 133239 instructions. The complete parent inverse, all six routed arguments, entire u64 opcode partition, original readonly closures, block/call ABI checks and direct-call acyclicity passed. The exact aggregate is 9,525,576 bytes with SHA256 e135fa0aa01a23ee6cd68352cbaae0ce773286c11445150db190b869ecd8a2a9. The source proof records the complete 2462-function dependency closure, including the retained original entry graph.

This publication is a source admission. Cold build and original numerical/Owner suites must be observed independently for this candidate. No prior runtime qualification or full PyTorch completion is transferred. Half/BFloat16 unary neg/square graph support remains a separate in-progress extension.

Run the frozen composer with the exact source parent:

```sh
python3 -I -S -B tools/current_runtime/typed_training_inplace_not_v1/compose.py --parent /path/to/aggregate2914.hepta --output /path/to/new-source
```
