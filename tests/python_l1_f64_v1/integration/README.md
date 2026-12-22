# Final client and independently rebuilt native integration

The public HIA build entry was executed in a new output directory. It restored
the frozen source inputs, applied the complete function delta and compiled all
31 units. Every object and the whole executable match the candidate image
`7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a`.
The [independent cold-build report](../../../tools/current_runtime/f64_scalar_broadcast_vjp_v1/validation/root/report.json)
and [complete controller/build records](../../../tools/current_runtime/f64_scalar_broadcast_vjp_v1/validation/root/records.tar.gz)
retain that separate execution.

The rebuilt executable was then used with the complete final twelve-module
client, including F64 L1, checkpoint hooks, Mish and SELU. The same Python
3.12.16 interpreter and frozen checkpoint reference observations were used.

| Population | Result |
| --- | ---: |
| Checkpoint control observations | 41 / 41 |
| Native F32/F64 state observations | 14 / 14 |
| Module regressions | 16 / 16 |
| SGD regressions | 25 / 25 |

All 56 native sessions terminate cleanly after 1,648 complete frames. All
nineteen source/reference inputs remain byte-identical before and after the
execution. Tensor arithmetic and state copies execute in HIA.

[`report.json`](report.json) records the six controller subprocesses, final
client identities and complete stream checks. [`records.tar.gz`](records.tar.gz)
contains all 420 original files, including the exact controller, source inputs,
reference observations, comparison reports and every native request and response.
The archive is 254,112 bytes, SHA-256
`e044fc254b31e299a59c2ad452a0b17c42e815b58cc68f664b556926b8b2d7ca`.

Recheck the complete saved comparisons, input bytes, subprocess results and
native streams without starting a native or Torch process:

```sh
python3 -I -S -B tests/python_l1_f64_v1/integration/verify.py
```

This integration is separate from the 482-case L1 matrix, its seven boundary
controls, and the 173/64 numerical regressions. The full PyTorch contracts and
default runtime retain their existing status.
