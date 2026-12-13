# Native F16/BF16 rank-N comparisons

This extension adds six out-of-place Boolean comparisons for the existing F16
(dtype 5) and BF16 (dtype 6) Tensor formats. The implementation is HIA source
compiled by the fixed native stack compiler and linker. Python is used for
source assembly and independent test controllers.

## Public commands

| Opcode | Inputs | Action 1–6 | Output |
| --- | --- | --- | --- |
| 177 | Same-dtype F16 | eq, ne, lt, le, gt, ge | Independent Bool Tensor |
| 178 | Same-dtype BF16 | eq, ne, lt, le, gt, ge | Independent Bool Tensor |

Each wire record is `(opcode, 1, action, left_handle, right_handle, 0, 0, 0)`.
The second word is the existing command version/action gate. Rank 0 through 64,
right-aligned broadcasting, supported strided inputs, and retained noAD views
use the existing Tensor/Storage/Version ownership protocol. Outputs have
fresh Storage and Version objects, offset and version zero, and remain valid
after both inputs are released.

NaNs compare unequal and unordered; both signed zero encodings compare equal.
The parent native `rankn_float_compare_combine` handles these rules using
unsigned IEEE words with the format-specific sign, infinity, and mask.
Two-byte words are read through the existing native `typed_load`; Bool words
are written by the existing native comparison store.

## Source boundary

The exact parent is `float_complete1593`, source
`33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf`.
There are 20 appended functions and one replaced public dispatcher. Every
other complete parent function is byte-identical. Removing the appended
functions and restoring the dispatcher reproduces the entire parent source.

The existing constructor already admits dtype 5/6 with two-byte storage.
The extension specializes admission, response, command, tensor, fill, and
available-storage bodies. It clones the eight-function layout dependency
chain and changes the element-byte-stride multiplier from four to two;
all shape/stride metadata words remain eight bytes. This distinction is
covered by empty inputs with strides near the signed 64-bit boundary.

No gradients, mixed-dtype promotion, `out=`, mutation, GPU execution, or full
PyTorch replacement is claimed. The inherited finite element/storage bounds
remain in force.

## Reproduction

Run `build.py --output <new-directory> --compiler <fixed-compiler>
--linker <fixed-linker>` with Python `-I -S -B`. Omitting `--parent`
reconstructs the complete source ancestry; supplying it requires the entire
exact parent aggregate. Both paths are checked against the fixed profile.
Every cold build compiles all 30 objects again.

The immutable profile records build identity and keeps
`runtime_qualified: false`. Runtime evidence is reported separately under
`tests/rankn_half_compare_v1/reports`. Both independent cold builds reproduced
the exact complete HIA source and ELF; the original complete build reader
checked 97 identical physical output files and 31 separate compiler/linker
observations without accepting restored receipts as a second build.
