# Native flip with raw Bool storage

Opcode **206** extends the separately preserved opcode 205 implementation to all
256 possible Bool storage bytes. The implementation still allocates a fresh
Tensor, Storage and Version, uses the existing preserve-format layout, and
executes coordinate reversal and all output writes in HIA. It adds no Torch
execution dependency, autograd support or accelerator route.

The required baseline is the complete 1,907-function source with SHA-256
`d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc`.
The composer preserves all 1,906 baseline functions other than the public router
byte for byte, saves the entire actual parent router as a fallback, and verifies
a complete source inverse. Compatible additive successors require the same
explicit `--baseline` file. The original 204 and 205 behavior remains present.

## Why Bool needs two copy modes

The fixed Torch 2.15.0+cpu reference has both canonicalizing Bool loads and
specialized byte-copy paths. A nonzero Bool byte therefore does not always become
one after `flip`. The relevant implementation is pinned to Torch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:

- [TensorTransformations.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorTransformations.cpp)
  selects actual reversal axes and uses `copy_` when no axis needs movement.
- [IndexKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/IndexKernel.cpp)
  contains the horizontal, vertical and channels-last copy paths.
- [TensorIterator.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
  and [TensorIterator.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.h)
  define stride ordering, dimension coalescing and contiguous-first-dimension
  admission.

`mode.hepta` evaluates the following condition once for each nonempty output:

1. At least one selected axis has extent greater than one and a nonzero input
   stride, so the reference wrapper performs an actual reversal.
2. A non-singleton axis has both input and output stride one, and that axis is
   not selected for reversal.

When both conditions hold, the selected Bool byte is stored unchanged. Otherwise
it becomes zero for a zero input byte and one for every nonzero input byte.
Other dtypes retain their original byte-preserving copy behavior.

The preserve-format output is dense on its non-singleton axes. Its unit-stride
non-singleton axis becomes the fastest active TensorIterator axis. Arbitrary
singleton strides do not change that axis after coalescing; zero singleton
strides in a preserved dense input remain ambiguous across all three operands.
The dummy input prevents coalescing across actual reversed axes. Consequently
the condition above reproduces the reference's contiguous-first-dimension
byte-copy decision without constructing a host-side TensorIterator.

| Example input layout | Reversed axis | Raw Bool result |
| --- | --- | --- |
| Dense `[5,13]`, strides `[13,1]` | 0 | Original bytes |
| Dense `[5,13]`, strides `[13,1]` | 1 | Zero/one |
| Transposed `[33,5]`, strides `[1,33]` | 1 | Original bytes |
| Overlapping `[4,17]`, strides `[1,1]` | 1 | Original bytes |
| Hole-strided `[4,17]`, strides `[40,2]` | Either | Zero/one |
| Scalar or empty dimension list | No actual movement | Zero/one |

## Composition and build

Six added HIA functions provide mode selection, storage writes, traversal,
allocation, protocol handling and response emission. The seventh added function
is the complete old public-router fallback. Allocation and copy functions are
derived by exact substitutions in the fixed original HIA bodies, with explicit
substitution counts, unique SSA definitions and resolved calls checked before
compilation. The standalone baseline successor has **1,914 functions**.

```sh
python -I -S -B tools/current_runtime/rankn_flip_rawbool_v2/build.py \
  --parent /absolute/path/to/1907/runtime.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-cold-build
```

The wire record is identical to opcode 205 except word zero is 206: version one,
action one, source handle, aligned signed-dimension-list payload and count, then
two zero reserved words. Existing dimension, malformed-input, handle, allocation
and no-autograd error statuses are retained. Whole-request rollback also covers
late failures after a successful raw Bool output allocation.

The [test suite](../../../tests/rankn_flip_rawbool_v2/README.md) retains all 942
original cases and adds 3,644 raw Bool cases. Finite CPU qualification does not
close the full PyTorch declaration, derivative or subsystem contracts.
