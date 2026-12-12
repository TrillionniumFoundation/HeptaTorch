# Direct native rank-N F32 add, sub and mul

Opcode164 extends the entire indexing1511 source with fourteen explicit HIA
functions. Tensor arithmetic, broadcasting, output layout and ownership run in
the native image. Python composes and checks source files and captures tests.

| Frozen identity | Value |
| --- | --- |
| HIA functions / objects | 1,525 / 29 |
| Source SHA-256 | `d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593` |
| ELF SHA-256 | `eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d` |
| Manifest SHA-256 | `cec0f8c61a9748a91e96b95660b7a2d17738a1ad5ec2f155f9b728952ca4c3ae` |
| Parent source SHA-256 | `1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459` |

The complete source inverse restores all 1,511 parent functions and every
original byte. Only the outer dispatcher changes; the other 1,510 parent bodies
remain byte-identical. `derive.py` checks every specialized HIA body against its
entire original body. It changes element loads, stores and byte strides to four
bytes while keeping eight-byte geometry words. The original F32 arithmetic
helpers and width-independent layout helpers remain unchanged.

The admitted interface is CPU F32, ranks 0 through 64, no autograd, same-dtype
operands and exact unit alpha. The result has independent Tensor, Storage and
Version identities. Scalars, broadcasting, ordinary strided inputs, empty
outputs and the existing default output-layout selection are supported within
the fixed runtime geometry limits. See [PROTOCOL.md](PROTOCOL.md).

## Actual results currently retained

Two separate complete cold builds passed all 29 object compilations and the linker; every object and the complete ELF are byte-identical. The
strict byte reader independently consumed the complete aggregate, every source
partition, all 30 process records and streams, tool binaries, literal linker
request and complete ELF. No compiled objects were reused.

The fixed ordinary native matrix passed **496 recipes / 1,488 arithmetic calls**,
with every rank from 0 through 64 represented. It retained 3,503 frames from 31
children and 3,472 complete Owner observations. Each case checks all three
operations, input immutability, distinct output Storage and Version, survival
after both input releases and final reclamation. Input geometries include dense
and transposed layouts, nonzero offsets, channels-last, broadcasting, overlapping
and zero strides, empty dimensions and same-handle operands.

The complete retained-byte replay also passed. It independently reconstructs the
wire bytes and consumes every original Owner block, while sharing the Cartesian
semantic checker with the native controller. It is not a second independent
numerical oracle. Its accumulated 2,427,011,328 Owner bytes are stored without
loss in 2,976 unique Owners and 8,028 compressed blocks.

The fresh pinned PyTorch producer and full independent integer IEEE reader now
passed all 496 recipes / 1,488 actual calls / 8,742 output words. The native/Torch
comparison matched all eleven snapshot fields, including complete physical
bytes and strides, with the original lifetime predicates preserved. The complete
new cold/native archive and seven-file reference are published in
[the independently restored execution record](../../../evidence/rankn-f32-binary1525-independent-20261212/README.md).
The original Torch producer verifies input invariance after each call but retains
only initial input snapshots; this boundary remains explicit in the new reader.

The initial local source-preparation process exited 137 before compilation. A
new captured preparation completed the entire source inverse, then the actual
cold build and numerical execution. The original termination observation is
retained; its cause was not established.

## Rebuild

```bash
python -I -S -B tools/current_runtime/rankn_f32_binary_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output /absolute/new-cold
python -I -S -B tests/rankn_f32_binary/native.py \
  --binary /absolute/new-cold/native/heptatorch \
  --build-report /absolute/new-cold/native/build.json --output /absolute/new-native
```

The finite matrix does not close all IEEE exceptional-value behavior, mixed
dtype promotion, arbitrary scalar alpha, all aliases, autograd or device/API
contracts. Parent qualification does not transfer to this image. Its original35
qualification and canonical promotion remain open; the build profile deliberately
keeps `runtime_qualified: false`. Full PyTorch contract closure remains 0/2590,
0/688 and 0/17; canonical800 remains the default.
