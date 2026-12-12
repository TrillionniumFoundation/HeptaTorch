# I64 broadcast bitwise native qualification

The existing 2,559-pair default-layout population is tested with three actual
Torch bitwise operations. Inputs cover rank 0–64, extrema, scalar/broadcast
pairs, shared storage, identical handles, non-contiguous/overlapping/zero strides,
empty tensors and incompatible shapes. Production operations execute in HIA.

The actual reference is CPU Torch 2.15.0+cpu, commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one thread. Original
observations/process streams remain. Three loaded core files match the pinned
official-wheel inventory before/after execution; this is not full installation
custody. Use fresh output directories with a cold i64_bitwise1440 build:

```sh
python3.12 -I -S -B tests/rankn_i64_bitwise/qualify.py \
  --binary /absolute/native/heptatorch --build-report /absolute/native/build.json \
  --reference /absolute/reference --output /absolute/new-run
python3.12 -I -S -B tests/rankn_i64_bitwise/replay.py \
  --native /absolute/new-run --reference /absolute/reference \
  --output /absolute/new-run/pure-replay.json
```

The collector accepts `--python`, `--lock` and fresh `--output`. Native
`--case-limit` is diagnostic; the pure reader executes neither Torch nor HIA.

| Gate | Actual result |
| --- | --- |
| Torch pairs / calls | 2,559 / 7,677 |
| Successful outputs / broadcast errors | 7,485 / 192 |
| Default layouts differing from contiguous clones | 4,956, all matched |
| Native frames / processes | 8,109 / 82 |
| Lifecycle / same-frame success / late failure cases | 12 / 3 / 8 |
| Actual allocation refusals / recovered outputs | 3 / 3 |
| Independent replay | 8,109 frames, 17,713 logical reads, 368 rejections |
| Archived physical matrix / lifecycle cases | 172 / 12 |

Every input-owned region is checked before/after operations, alongside output
logical/physical bytes, owner independence, full rollback, alias survival and
cleanup. All raw frames are retained; complete physical snapshots cover the
reported subset. Pure replay independently derives bitwise values and compares
layout with actual Torch. [Evidence](../../evidence/rankn-integer-kernels-20261212/README.md)
binds the exact source/image. Original35 and full system/declaration acceptance
are separate requirements.
