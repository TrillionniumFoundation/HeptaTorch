# Fixed Torch F32 Hardsigmoid / Hardswish review

This is a read-only source and actual-ELF review. No Torch kernel, HeptaTorch
image, or compiler was executed by this review. The predicted words below are
inferences from the pinned C++ source and the actual AVX2 instructions; the
independent strict reference probe specified below must confirm them on the
reference host. No new numerical qualification is claimed.

## Exact evidence

The complete official `libtorch_cpu.so` is 440,280,512 bytes, SHA-256
`afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170`.
It was read from
`/home/qq/heptatorch-cbbf7222-20261208/strict-oracle-v1/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so`.
The whole ELF was hashed before extracting its symbol table and the exact four
F32 AVX2 callback bodies. Read-only binutils disassembled copied function bytes;
the copied bytes were compared to their original ELF offsets and hashes.

The original Activation.cpp is SHA-256
`66cca1278103413ab9c566585004f58213a5f870a4daa07c0bc75bd2f30b19b1`.
The complete vec256_float.h and Loops.h are from upstream commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; their SHA-256 values are
`cbb3e06a833ad6cbd6a63b2c8358b9a7b59bc4866278596a9956e65c02634131`
and `5d9a5f97ec7aec013103bc44036dcf70fe8d69b81851f608061c5e86e080e433`.
`reviewed-inputs.json` preserves these complete identities.

| F32 callback | ELF virtual address / file offset | Bytes | Code SHA-256 |
| --- | ---: | ---: | --- |
| Hardsigmoid forward | 131483728 | 2438 | `57de5b31a4ae8c3109a45f37d9cb997af2b61d1b01518fbfa3273d58b2acb20d` |
| Hardswish forward | 131504224 | 2522 | `819309ce53364ac5714454f17bf658d5118e4dbf97d62d37e50216ec8c472cf8` |
| Hardsigmoid backward | 131593280 | 5173 | `44bdcc5e6fc6342c91316d53e2c251a8c07f386642a52a36209d32343b1acee1` |
| Hardswish backward | 131650464 | 1416 | `e55c616ecf2da6611cad775be4ef206998c98ba5ccad3e6399fbeebe41720278` |

The complete remote disassembly receipt is
`/home/qq/heptatorch-cbbf7222-20261208/hard-activations-libcpu-research-v2/disassembly/report.json`,
SHA-256 `884a0f1425d51710a05ce242e195546bf4cad65fad47d89727e6190f224f6c5c`.
The four complete `.asm` files next to this document are byte-identical copies.

## NaN and zero behavior

Write `quiet(x) = x | 0x00400000` for a binary32 NaN word. The official vector
maximum/minimum operations OR their result with an unordered-comparison mask,
which produces exactly `0xffffffff`. The actual callbacks retain this OR in the
explicit vector loop. The compiler-generated SIMD instructions in scalar
`basic_loop` paths do not add this OR; they retain scalar clamp semantics.
Therefore, using a SIMD register in the disassembly is not by itself evidence
that the explicit vector NaN rule applies.

Loops.h processes two eight-float vectors per explicit AVX2 iteration. The
prefix has length `16 * floor(inner_extent / 16)` in each coalesced iterator row.
The remainder uses `basic_loop`. Both the inner iteration order and its extent
must be derived from the actual output/input strides and broadcast rules.

| Operation and condition | Predicted exact result |
| --- | --- |
| Hardsigmoid forward, NaN input, scalar/basic-loop path | `quiet(input)` |
| Hardsigmoid forward, NaN input, either explicit vector half, including broadcast | `0xffffffff` |
| Hardswish forward, NaN input, first eight lanes of a normal explicit vector pair | `0xffffffff` |
| Hardswish forward, NaN input, second eight lanes, scalar/basic-loop path, or broadcast-input vector loop | `quiet(input)` |
| Hardsigmoid backward, input outside the open interval (-3, 3), including any NaN | `0x00000000`, regardless of the incoming gradient |
| Hardsigmoid backward, input inside (-3, 3), NaN incoming gradient | `quiet(incoming)` |
| Hardswish backward, NaN input, scalar/basic-loop path | Incoming word copied unchanged, including a signaling NaN |
| Hardswish backward, NaN input, explicit vector path | `quiet(input)` in both halves, including when the incoming gradient is another NaN |
| Hardswish backward, ordered input <= -3 | `0x00000000` |
| Hardswish backward, ordered input >= 3 | Incoming word copied unchanged |

These are the relevant actual Intel-syntax instructions:

- Hardswish forward, first half: `0x7d69dc1 vmulps ymm0,ymm5,[x_first]`.
  `ymm5` is the all-ones clamp NaN. The clamp is the first multiplication operand.
- Hardswish forward, second half: `0x7d69dbd vmulps ymm1,ymm1,ymm3`.
  `ymm1` is the original input and `ymm3` is its clamped value.
- Hardswish forward, broadcast input: `0x7d6a0dd vmulps ymm0,ymm3,ymm0`.
  `ymm3` is the broadcast original input; the result is stored into both halves.
- Hardswish backward, ordinary vector inputs: `0x7d8d7f9` and `0x7d8d81e`
  both multiply the factor `(self / 3) + 0.5` first, with incoming gradient
  in the memory operand.
- Hardswish backward, broadcast gradient: `0x7d8d491` and `0x7d8d4b8`
  also multiply the factor first. Broadcast self: `0x7d8d6c6` and
  `0x7d8d6cc` again multiply the factor first.
- Hardswish backward scalar arithmetic uses `0x7d8d87c vmulss xmm1,xmm1,xmm0`,
  with incoming first; however the NaN-self and >=3 branches bypass arithmetic
  and retain the incoming word.
- Hardsigmoid ordinary vector clamp uses unordered comparison plus OR at
  `0x7d64d65/6a`, `0x7d64d76/7b`, `0x7d64d83/88`, and `0x7d64d90/95`.
  It then uses real `vdivps` by six at `0x7d64d99` and `0x7d64d9d`.

The existing leaky phase helper can supply iterator geometry, including its
explicit first-half/second-half distinction and broadcast flag. Its NaN
multiplication priority policy must not be reused unchanged for Hardswish
backward: both vector halves use factor-first order here.

The reviewed global addf, mulf, and divf canonicalize every NaN to `0x7fc00000`.
Consequently, wrapping only the multiplication is insufficient if its NaN
result is subsequently sent through the global divf. Handle the operation's
NaN cases before these global arithmetic functions, or preserve the private
NaN word through every following operation.

For Hardswish, `-infinity * +0` is an invalid multiplication and needs the x86
negative-indefinite word `0xffc00000`; a following global divf would destroy
that sign. The strict probe must explicitly confirm it. Finite negative values
<= -3 and input -0 produce -0 in the forward operation. Hardsigmoid(-3)
produces +0. A large finite positive input must retain the source sequence
`(input * clamped) / 6`: replacing this with `input` on the upper branch can
remove an intermediate overflow that the actual Torch kernel performs.

## Independent strict reference probe

Use a fresh research worker and output directory, the existing strict Python,
`ATEN_CPU_CAPABILITY=avx2`, and one OMP/MKL/OpenBLAS thread. The supervisor takes
the existing oracle.lock and starts the worker's timeout only after acquisition.
Capture the actual argv, interpreter and script identities, environment, PID,
stdout/stderr EOF, exit status, and the actual locked library SHA. Use the
unchanged pinned_reference_custody import capture, original pytorch_oracle
metadata branch and complete wheel-entity capture. Preserve every one of the
original eleven provenance checks. Label the result reference behavior research,
not HeptaTorch qualification.

Construct tensors from integer words packed directly into bytearrays and
`torch.frombuffer(..., dtype=torch.float32)`. Never construct a NaN via a Python
float. Capture complete original storage and logical bytes, dtype, shape,
strides, offset, requires-grad flag and version. Keep all outputs as integer
words or raw bytes. Store a JSON descriptor plus complete binary streams.

Use at least these input words:

`00000000 80000000 7f800000 ff800000 3fc00000 bfc00000 40400000 c0400000
403fffff 40400001 c03fffff c0400001 7fc12345 ffc54321 7f812345 ff854321
7fffffff ffffffff 00000001 80000001 7f7fffff ff7fffff`.

Use incoming words:

`00000000 80000000 3f800000 bf800000 7f800000 ff800000 7fcabcde ffcab123
7f812222 ff822222`.

Repeat each selected input/gradient pair in every lane, so distinct NaN payloads
cannot be confused with lane movement. Cover ordinary contiguous lengths
1, 7, 8, 15, 16, 17 and 33; step-two length33; stride-zero self; stride-zero
incoming gradient; padded three-by-seventeen rows; and a transposed
seventeen-by-three view. For the length33 case, retain all33 words and compare
positions0..7,8..15,16..23,24..31 and32 separately. Probe both NaN operands with
different signs/payloads, including all signaling/quiet pair combinations.

Invoke the public functional Hardsigmoid and Hardswish APIs and obtain the
public backward result using `torch.autograd.grad` with the exact recorded
incoming view. A separate optional direct ATen-backward call may isolate the
kernel from accumulation, but must be labeled as such and must not replace
the public autograd observation. Include -1.5 with infinite or signed-zero
incoming gradients to exercise the zero derivative factor. Include large
finite positives to retain overflow order. Preserve -3/+3 endpoint behavior,
and compare the incoming signaling-NaN words at >=3 without quieting them.

The original852 integration assertions stay unchanged. The research records
establish exact constants/operand priority for the new private helpers; they
do not replace any existing reference matrix, native run, or physical reader.
