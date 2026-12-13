# Native rank-N floating comparisons

This HIA extension adds F32 and F64 tensor `eq`, `ne`, `lt`, `le`, `gt`, and
`ge` to the complete shared floating core. It produces independent Bool tensors.
All 1,562 non-dispatch functions in the 1,563-function parent remain byte
identical. The composer retains the complete old dispatcher and proves a whole
byte inverse to that parent.

The numeric comparison executes native integer HIA instructions. NaNs are
unordered and unequal, both signed zeros compare equal, and the remaining IEEE
encodings use sign-aware ordered keys. No host-language tensor calculation is
part of the runtime. F32/F64 input permutation and checked broadcast addressing
come from the existing typed arithmetic paths; output storage and empty-output
stride arithmetic use Bool element width.

## Actual verification

| Item | Observed result |
| --- | --- |
| Complete HIA functions / fresh objects | 1,577 / 30 |
| Source SHA-256 | `2dc59bf1f27539ee41df5dad7ac11f75fa9989a31fc12859d52249ec5e0de2ff` |
| Native SHA-256 | `f9776ff7ee1967387a10853f3ad520b05d85cf2dc3564698a8d60172369619a1` |
| Standard independent cold builds | All 30 objects and executable match; 31 separate process records per build; 97 complete files byte-identical |
| Main comparison matrix | 916 input pairs, 5,496 operations, 43,368 Bool results |
| Actual PyTorch | Pinned official 2.15.0+cpu, AVX2, one thread; every output's values, shape, stride, physical bytes and ownership fields match |
| Independent value oracle | Python comparisons on directly decoded IEEE values; distinct from the HIA bit-order implementation |
| Complete native replay | 58 native processes, 9,218 frames and 9,160 complete Owner observations consumed |
| Protocol rejection | 172 refused transactions with full Owner rollback; format, handles, dtype, broadcast and late transaction failure |
| Retained views | 60 comparisons after releasing the public root, with private root and output lifetime checks |
| Real allocation refusal | 12 allocation failures, each followed by a successful smaller comparison in the same process |
| Complete control replay | 346 frames and 474 complete Owner observations consumed |

The main matrix includes every rank from 0 through 64, same-handle operands,
scalar tensors, broadcasting, offset/gapped/overlapping/zero strides,
channels-last inputs, ordinary empty tensors, and every ordered pair from each
32-value IEEE boundary set. Those sets contain signed zeros, subnormals, finite
extrema, infinities and quiet/signaling NaN payloads.

The resource test uses an observed 24 MiB `RLIMIT_AS` and a 16 MiB Bool output
within the inherited element-count limit. An initial attempt exceeded that
count limit and was rejected before allocation; a second pressure setup was
interrupted during its large fill loop. Both remain recorded as unsuccessful
test attempts. They do not supply the final allocation results.

[Validation summary](evidence/validation.json) retains the complete small reports
and exact identities of their original execution records. Compiler inputs,
objects, raw native streams and Owner blocks remain in the execution workspace;
this directory does not claim to bundle a portable raw-evidence archive.

## Protocol

The eight request words are `(opcode, 1, action, left, right, 0, 0, 0)`.
Opcode **171** selects F32/F32 and **172** selects F64/F64. Actions **1–6**
select `eq`, `ne`, `lt`, `le`, `gt`, `ge`, respectively. Both operands must be
live supported no-gradient CPU tensor handles. The result is a new Bool tensor
with independent Storage and Version, a zero storage offset and no view base.
Existing opcode 147 handles querying, reading and releasing the result.

## Reproduce

Use the [fixed native toolchain](../rankn_toolchain/README.md), CPython 3.12 and
new output directories. The default composer reconstructs its parent. An
optional `--parent` accepts only the entire fixed float-core1563 aggregate with
SHA-256 `38fa97a5dd2dba7c1a21335e83ea44cf404080d26265f74cc5aee04aa712fb4a`.

```sh
python3.12 -I -S -B tools/current_runtime/rankn_float_compare_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker --output /tmp/compare-cold

/absolute/official-torch-python -I -B tests/rankn_float_compare_v1/reference.py \
  --wheel /absolute/torch-2.15.0+cpu.whl --output /tmp/compare-reference

python3.12 -I -S -B tests/rankn_float_compare_v1/native.py \
  --binary /tmp/compare-cold/native/heptatorch \
  --build-report /tmp/compare-cold/native/build.json \
  --reference /tmp/compare-reference --output /tmp/compare-native

python3.12 -I -S -B tests/rankn_float_compare_v1/replay.py \
  --execution /tmp/compare-native \
  --build-report /tmp/compare-cold/native/build.json \
  --output /tmp/compare-replay.json

python3.12 -I -S -B tests/rankn_float_compare_v1/controls.py \
  --binary /tmp/compare-cold/native/heptatorch \
  --build-report /tmp/compare-cold/native/build.json --output /tmp/compare-controls
```

`controls.py --replay /tmp/compare-controls` consumes the complete recorded
control traffic and physical Owners. Both replay commands execute neither
native code nor Torch. `check_build.py` retains the unchanged complete
arithmetic build reader, binding it to this exact source-owned profile.

## Remaining scope

This is the inherited bounded CPU tensor/tensor domain: rank 0–64, same dtype,
no autograd state, and at most 2^24 nonempty output elements. General scalar and
mixed-dtype promotion, acceptance of gradient-bearing operands, out/in-place
variants, accelerators and the full upstream contracts remain open. The
canonical application is not promoted here. Parent arithmetic/unary execution
results are not transferred to this new image; a combined release needs its
own complete family and original35/F64 qualification.
