# Native rank-N F32/F64 trunc, floor and ceil

This HIA extension adds rounding to the existing CPU unary interface for ranks
0–64, nonzero offsets, dense permutations, gaps, overlap and zero strides.
The native iterator, allocation, Tensor/Storage/Version ownership and transaction
bodies remain unchanged. HIA performs all tensor arithmetic.

Each request retains eight little-endian unsigned 64-bit words:

```text
(opcode, 1, action, public_tensor_handle, 0, 0, 0, 0)
```

| Field | Meaning |
|---|---|
| Opcode | 169 F32, 170 F64 |
| Existing actions | 1 neg, 2 abs, 3 sign |
| New actions | 4 trunc, 5 floor, 6 ceil |
| Input | Same-dtype CPU noAD tensor with admitted nonnegative geometry |
| Output | Fresh independent Tensor, Storage and Version, zero offset |

Version, action and reserved words are validated before handle lookup. Invalid
format/dtype/gradient domains retain status 7; invalid or stale handles retain
status 1; actual allocation refusals retain status 3. Failed frames preserve
the complete committed Owner and publish no partial result.

Two command action ceilings and two value dispatchers change. Original value
bodies remain under exact aliases, and the two existing native rounding scalar
bodies are copied with symbol-only renames. Every other inherited function is
byte-identical, and composition reconstructs the complete parent source.

The new F64 wrapper quiets signaling NaNs for rounding, matching the exact
current CPU Torch reference. Initial native execution exposed the historical
scalar `trunc` helper's different behavior; the original failure is preserved.
Actual 0-D, vector, strided and broadcast observations all required quieting.
The scalar helper itself and inherited neg/abs/sign remain unchanged. F32
rounding already matched. Signed zeros, infinities and finite results retain
their exact observed bytes.

The fixed upstream implementation uses VML in
[UnaryOpsKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/UnaryOpsKernel.cpp),
with the double-precision MKL specialization in
[vml.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vml.h).

## Reproduce source

```sh
python3 -I -S -B tools/current_runtime/rankn_rounding_v1/compose.py \
  --parent /absolute/source2019/aggregate.hepta --output /new/rounding-source
```

The default parent is the exact common2019 source. For composition after an
independent extension, supply its complete `--expected-parent-sha256`; all four
affected inherited bodies must still match their originals. Source admission
checks the complete inverse, declared scalar bodies and resolved native callees.

The standalone source has 2,023 functions and SHA-256
`f0e52e2bc567cd0621e583fbe3b010c183828ecd49ae2d6a2a55e515713a6e24`.
Partition with the existing `integrated_is_set_to1317_v1/partition_portable.py`
and cold-build all 37 units through `linker_input32_v1/portable.py`, retaining
the fixed compiler, input32 linker, RNG and Owner units. The tested ELF is
`7886b4d3e536c4f6c5828ca168774319e2670f7cd937caeddd4cff9770fa92a6`.

## Actual finite qualification

Both the standalone2023 and combined2035 images passed the same complete new
gate: 322 ordinary recipes, 12 genuine retained-root views, 2,004 actual unary
calls and 134,256 compared elements. Half the calls exercise new rounding;
half exercise inherited unary operations. Every rank, every exponent class,
raw IEEE inputs, NaNs, signed zero, empty and strided geometries are included.
All eleven output snapshot fields and complete physical/logical bytes match
actual Torch 2.15.0+cpu on AVX2 with one thread.

Each image also passed 78 protocol/dtype/late-frame refusals, six actual
allocation refusals, 12 smaller-request recovery calls, 336 stale-input
rollbacks, 3,843 frames and 4,194 complete Owner observations. Outputs survive
input release and all ownership is finally reclaimed. Allocation recovery uses
smaller requests on the same child; identical-request recovery is not claimed.

See [test commands](../../../tests/rankn_rounding_v1/README.md) and the
[exact qualification](../../../tests/rankn_rounding_v1/qualification.json).
This is a noAD, same-dtype CPU extension within the existing finite geometry
and resource domain. Defaults and complete PyTorch acceptance counts are unchanged.
