# Native rank-N I64 neg, abs, sign and bitwise_not

This component adds six HIA functions over the complete index_select1434
runtime. Opcode 157 exposes four single-input CPU I64 operations for ranks 0–64,
including checked strided reads, default output layout, independent allocation
and the existing transaction/ownership machinery. Numerical work executes in
the linked HIA machine code. Python constructs source, collects an independent
reference and observes the native child.

The composer preserves all 1,433 non-dispatcher parent bodies byte for byte,
retains the original dispatcher under a new name and verifies a complete byte
inverse to the 1,434-function parent, including the inherited source chain.
See [PROTOCOL.md](PROTOCOL.md) for wire records and exact limits.

| Artifact | Identity |
| --- | --- |
| Complete source | `4cd967037e59c427952d9fd0120644d0fc3e19a3e2f33126b997a9570a871c25` |
| Native ELF | `71668280df69fe3bb0c9b1408be6db2bce821d514d406c447d5110220fbcf06d` |
| HIA functions / fresh native objects | 1,440 / 28 |
| Native compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Native linker | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

## Actual qualification

The independent pinned Torch collector executed **1,295 input cases and 5,180
unary calls**: 5,148 successes and 32 expected huge-empty layout refusals. The
exact HIA image passed that complete matrix, protocol and alias-lifecycle
controls, late-frame rollback, four actual allocation failures and four small
recoveries in the same limited child. Its 43 native processes retained 4,006
original frames. Two independent cold builds produced identical complete
source, all 28 objects and final ELF.

The numerical driver compared dtype, all output strides, logical bytes and
physical Storage bytes with the actual reference, and compared all input-owned
regions before/after. The independent reader replayed all original frames,
checked separate full-width integer arithmetic and 80 archived physical matrix
cases. It confirmed 5,157 successful operations including controls/recoveries,
102 failed transactions and 71,300,448 bytes of complete rollback comparisons.
Eleven mutations of actual response/command records were rejected by the
semantic reader while the unchanged original was accepted.

See the [test suite](../../../tests/rankn_i64_unary/README.md) and its compact
qualification report. These finite CPU results do not qualify original
35-group regression, full F64-view regression or complete PyTorch APIs. The
full-acceptance denominators remain unchanged.

## Rebuild

Use fresh output directories and the fixed native tools:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_i64_unary_v1/compose.py \
  --output /absolute/new-unary-source
python3.12 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /absolute/new-unary-source/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name rankn-i64-unary1440-v1 --prefix rankn_i64_unary1440 \
  --output /absolute/new-unary-partitions
python3.12 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py \
  --manifest /absolute/new-unary-partitions/manifest.json \
  --source-root /absolute/new-unary-partitions \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output /absolute/new-unary-native
```

Build success is PASS_NATIVE_BUILD_ONLY; numerical execution and readback are
separate gates. Combining this component with another creates a new complete
source/image identity and requires fresh execution.
