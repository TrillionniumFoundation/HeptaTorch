# Rank-N F32/F64/F16/BF16 ReLU candidate

This standalone successor extends the exact 1,660-function HIA aggregate with
21 functions, for 1,681 functions in 32 compilation units. Four new command
routes leave the earlier unary protocols and their rejection domains intact.
Only the outer dispatcher is replaced; its complete previous body is retained
as the fallback. The other 1,659 parent functions remain byte-identical, and
`compose.py` reconstructs the complete parent byte stream.

| Opcode | Input and output dtype | Action |
| --- | --- | --- |
| 186 | F32 | 1: ReLU |
| 187 | F64 | 1: ReLU |
| 188 | F16 | 1: ReLU |
| 189 | BF16 | 1: ReLU |

Requests use version 1, a public source handle and four zero reserved words.
The native implementation admits CPU/no-autograd tensors of rank 0–64 and
returns independent Tensor, Storage and Version objects. It uses the parent's
checked layout, address, allocation, retained-view and transaction machinery.
Python composes source and conducts independent validation; the production
ELF performs all ReLU computation without Python or Torch.

The value kernels use explicit HIA integer and bit operations. Negative
nonzero values become positive zero; negative zero is preserved. Wide-float
NaNs retain their bits. Under the selected Torch AVX2/single-thread reference,
F16/BF16 scalar NaNs preserve their bits, whereas complete 32-element vector
prefixes quiet F16 NaNs and map BF16 NaNs to `0xffff`. The existing HIA unary
geometry computes coalesced inner spans and scalar tails.

## Build and validation status

The first complete 32-object cold compilation was observed to return
`PASS_NATIVE_BUILD_ONLY` before an execution-environment replacement. Its
console output identified the source and ELF below. The original local build
receipts and bytes became unavailable during that replacement. They therefore
do **not** provide retained build qualification. The second build and numerical
tests had no retained completed result at that point. Source and test code were
recovered, and two fresh complete compilations have now passed the unchanged
cold-pair reader. They independently compiled 32 objects each; the reader
verified 103 byte-identical files and 33 separate compiler/linker process
records. The native ELF below was reproduced exactly in both directories.

Native controls and their complete physical replay also passed: 120 refusal
transactions, 20 retained-view calls, four actual allocation failures under
24 MiB address-space limits and four successful smaller allocations in the
same processes. Replay consumed all 324 frames and 348 Owner observations.
Compact source, build, pair and control reports are in
`tests/rankn_relu_v1/reports/`. The fixed 1,706-recipe actual Torch/native matrix
is still pending; build/control acceptance alone is not numerical qualification.

| Reproduced artifact | SHA-256 |
| --- | --- |
| Complete parent1660 source | `6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904` |
| Complete ReLU1681 source | `b1e01208a5f2146a23eb9d39bab259dee79a7f156ae44ca11f8ed61db25f5f27` |
| Native ELF, 6,709,248 bytes | `6ebc9fa6aa4b6131185633f4414dc7b21192ec9f814c0a7ffa9c8981de8be61e` |

`build.py` checks the profile, every explicit HIA file, the whole source,
partition manifest and fixed compiler/linker before producing a new complete
build. It verifies the expected ELF rather than accepting an arbitrary binary.
Use two distinct, new output directories and preserve their entire contents:

```sh
python3 -I -S -B tools/current_runtime/rankn_relu_v1/build.py \
  --parent /absolute/complete1660/runtime.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output /absolute/new/cold1
```

Omitting `--parent` reconstructs the entire source ancestry. `--check-only`
checks source and partition identities without starting the native tools.
See `tests/rankn_relu_v1/README.md` for the new validation population.

This candidate does not promote the default runtime, transfer parent numerical
acceptance, or close public PyTorch, autograd, device or distribution contracts.

