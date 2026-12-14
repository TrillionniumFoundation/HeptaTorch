# Rank-N typed fill1504: finite execution checkpoint

This checkpoint records direct native opcode163 on the standalone 1,504-function
HIA image. It does not transfer qualification to a different linked image.

| Actual gate | Observed result |
| --- | --- |
| Complete frozen source inverse | Six added functions, only outer dispatcher changed; 1,497 prior functions byte-identical |
| Cold build and strict byte reader | 28 objects, 29 actual compiler/linker processes, all original streams and linker inputs verified |
| Ordinary native execution | 168 recipes, 672 fills, 336 views, 2,195 frames, 11 children, 2,184 whole Owner observations |
| Retained native-byte replay | All frames and Owners consumed; independent wire decoder, shared Cartesian semantic checker |
| Actual pinned CPU PyTorch reference | 168 recipes, 672 actual fills, 336 actual view operations |
| Independent reference reader | All 1,512 phases and 168 complete lifetimes; exact scalar words, geometry, physical/logical bytes, Version, real root/base and weak references |

The input population SHA-256 is
`1db4e3c681d447ecffb7ab3e7a1baebbc411041f7f697cd802cb4dbf5809e795`.
The complete source SHA-256 is
`a6777a917fc3a59043aa9b2e3e1692c41fb1109a8158fa56b5b129fdc1bb188c`;
the linked ELF SHA-256 is
`0665ba7b83cc365b89c99030170a995559bbcc980210fee1f4107e79b8843c92`.

## What is included

`reference/` contains all seven original reference artifacts, including the
67,886-byte compressed observation stream, report, complete process stdout and
stderr, process record and both process-map observations. The four exact
reference producers and the independent reader are in `tests/rankn_fill/`.
The original reference JSON bytes, including exact I64 values and nanosecond
identities, were copied unchanged. They were not converted through JavaScript
numeric values.

`checkpoint/` contains the original small cold/native/reference receipts, the
native retained-byte replay result, the independent reference replay result and
its actual local subprocess streams and EOF record. The successful local pure
reader is distinct from an earlier remote launch with unknown execution state;
the latter observation is retained separately and is not labeled successful.

The complete cold compiler streams, linked image, native requests/responses and
whole-Owner block store are retained externally at the durable execution paths
listed in `qualification.json`. They are **not included in this checkpoint**.
Consequently this checkpoint is not a self-contained replay of the native
execution. A later full archive publication is still required. The complete
small PyTorch reference portion can be independently read now:

```bash
python -I -S -B tests/rankn_fill/verify_reference.py \
  --reference evidence/rankn-fill1504-native-20261212/reference \
  --test-root tests --output /absolute/new-fill-reference-verification.json
```

The first native attempt stopped before native requests because a transport
dependency was absent. Its failure remains at the original durable location;
the successful second attempt used a separate directory with all 14 producer
dependencies and identical HIA bytes.

## Bounds

This primitive takes a word already encoded in the destination dtype. The six
admitted CPU dtypes are F32, Bool, I64, F64, F16 and BF16, without autograd. The
fixed matrix uses scalars and selected ranks through 64, ordinary strided,
overlapping, zero-stride and empty layouts, exact I64 extrema, signed zero and
genuine retained-root views. It does not establish every dtype/device/API
contract, arbitrary Python scalar conversion or tensor-valued fill overloads.

The operation creates no new Tensor, Storage, geometry hold or Version; the
enclosing transaction still clones its Owner and may change the Owner address.
The native replay shares its semantic checker with the native controller and
is not claimed as a second independent numerical oracle. The separate actual
PyTorch process and independent reference reader provide the numerical
reference. Package custody covers the pinned official wheel and three loaded
members, not all installed dependencies.

Original35 qualification on this image, the complete operator/derivative
contracts and all 17 complete subsystems remain open. Canonical800 remains the
default. Global full-contract closure is still **0/2590 native, 0/688 derivative,
0/17 subsystem; HOLD**.
