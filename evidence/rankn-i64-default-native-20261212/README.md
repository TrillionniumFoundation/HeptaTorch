# Native I64 arithmetic with default TensorIterator output layout

The [1383-function HIA candidate](../../tools/current_runtime/rankn_i64_default_binary_v1/README.md)
adds opcode 150 for rank-0-to-64 I64 add, subtract and multiply. It plans the
fixed PyTorch default output strides and writes through the result's real
geometry. The earlier opcode 149 keeps its explicit C-contiguous contract.

## Actual implementation and execution

| Check | Actual result |
| --- | --- |
| Complete cold build | 27 fresh objects; 5,898,240-byte Linux x86-64 ELF |
| Separately executed fixed PyTorch reference | 2,559 pairs; 7,677 requested operations |
| Successful default outputs | All 7,485 match shape, strides, logical values and physical bytes |
| Incompatible broadcast inputs | All 192 requests refuse transactionally |
| Native execution | 8,109 frames in 82 clean native processes |
| Lifecycle controls | 12 alias lifecycles, three positive frame-local reference chains, eight late failures |
| Real allocation failure | Three refusals under an observed 56 MiB address-space limit; subsequent small operations recover |
| Complete Owner rollback comparison | 257,240,832 bytes |
| Independent replay | All 8,109 frames, 7,527 successful operations including controls, and 368 refusals |

Source SHA-256:
`d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf`.
Executed ELF SHA-256:
`1b6bc205e0db9a4c8c596d58c699c0b533d96856b3ed1f77d1104f0c0ade1ef3`.

The [complete qualifier and raw evidence](../../tests/rankn_i64_default_binary/README.md)
retain both default and explicitly contiguous Torch observations. In this
expanded matrix, 4,956 successful default outputs differ from C-contiguous
strides. The new native outputs match the original default observations.
The independently executed [layout model](../../tests/rankn_binary_default_layout/README.md)
also matches the finite matrix, including the channels-last path; model results
are not used as a substitute for native execution.

## Re-executed inherited behavior

The new 1383 executable independently passes the unchanged 1,656 original
Tensor cases, 25,019 frames and 35,123 physical Owner observations. The exact
new-image receipt is [tensor-regression.json](tensor-regression.json).

The old 1317 baseline, new legacy-only session and new mixed legacy/rank-N
session pass 423 frames and 1,494 assertions. Their 18 shared numerical
observations agree. Independent replay checks every frame and 85 complete
rollback observations totaling 59,417,040 bytes. The actual receipts are
[legacy-regression.json](legacy-regression.json),
[legacy-replay.json](legacy-replay.json) and
[the explicit admission identity](legacy-adapter.json).

Crossing a normal partition boundary gives this candidate 27 objects. The
inherited adapters replace only the fixed build-admission step with a complete
1383-source/27-object validator. They retain the original case producers,
protocol, numeric assertions and physical Owner checks. They do not manufacture
26-object metadata or transfer a prior image's PASS. The larger inherited raw
directories are not duplicated in this small supplement; the unchanged
controllers and complete published reference regenerate them.

## Remaining compatibility gaps

The separately captured huge-empty Torch results expose two overflow geometries
for which all three Torch operations succeed while the checked native byte
stride domain refuses status 2. A third geometry is admitted by the HIA tensor
protocol although Torch rejects the input construction itself. These are
explicit remaining compatibility differences, not matching default-layout
results. The [reproducible comparison](../../tests/rankn_i64_default_binary/evidence/huge-empty-comparison.json)
retains the exact original Torch and native observations.

The supported contract remains CPU I64 without autograd, dtype promotion,
alpha, division, in-place/out variants or GPUs. Complete original35 execution
and complete PyTorch API/system qualification remain separate unfinished work.
