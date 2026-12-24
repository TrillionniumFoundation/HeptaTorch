# Current I64 bitwise shifts

This source extension adds CPU I64 tensor/tensor left and arithmetic right
shifts to the current 4211-function HIA runtime. Opcode158 keeps version1 and
its eight-word packet. Actions1/2/3 remain AND/OR/XOR; actions4/5 select left
and right shift. The dtype2/no-gradient admission, rank0..64 broadcasting,
default output layout, independent Storage/Version ownership, and allocation
and traversal paths retain the current HIA implementations. Whole-Owner
transactional rollback is a required actual native observation below.

## Exact current source change

The two whole original functions are taken from the recovered current
scan3920v1_08 and scan3920v1_13 units. Current r43 local getter calls are retained.
The command changes one action-ceiling constant from3 to5. The scalar combine
retains the three old operations and adds six blocks and nineteen instructions.
No function, call site, ABI, import, export, compiler limit, or existing tensor
allocation/traversal implementation is added or removed.

Left shift checks the encoded I64 count before forming a bounded power of two
and applying wrapping unsigned multiplication. Arithmetic right shift uses a
sign mask and a bounded logical shift, including negative input words.
The target CPU scalar behavior is taken from the complete fixed PyTorch
BinaryOpsKernel.cpp at31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457:
left counts outside0..63 produce0; right counts outside0..62 use the sign bit.
This is the specified CPU target in this finite component; broad platform or
undefined-input guarantees are not inferred.

## Executable complete-source gate

After the fixed retained-source recovery produces source70 and client14:

~~~text
python3.12 -I -S -B continuation/i64_bitwise_shift_v1/apply_shift.py \
  --repository ABSOLUTE_CHECKOUT \
  --input ABSOLUTE_CHECKOUT/continuation/i64_bitwise_shift_v1/input.json \
  --input-sha256 baf1b9edd34799156f6415a25e4851af7d412e21cf037d1b2b2ecb51849fae12 \
  --source ABSOLUTE_RECOVERY/source70 \
  --client ABSOLUTE_RECOVERY/hardsigmoid-client14 \
  --output ABSOLUTE_FRESH_OUTPUT
~~~

The gate reads all original70 source files and14 client files, uses the exact
current builder to check all4211 function bodies and52 units, checks both full
replacement functions and both predetermined complete unit bodies, and proves
the complete aggregate/unit/manifest inverse. The old image identity and only
the two changed object identities are removed from the candidate manifest;
the other50 expected object identities and all14 limits remain intact.

source_controls.verify_shift_functions(original_functions, final_functions)
is also the composition interface. It binds the exact original and final
two whole bodies before running controls on a final joint source. It does not
require unrelated final units to equal a standalone candidate.

## Evidence and actual execution boundary

The author executed a complete-body hosted HIA word reader using full-width
integers:7761 old-operation comparisons,29452 shift comparisons,144 command
format cases with136 unchanged old traces, and10 missing-handle cases passed.
Both complete units retained all other function bodies and original call order.
The complete-derivation file records these actual hosted checks.

The executable CPython source controls additionally include eight targeted
semantic mutations. They and the original full-source gate require actual
execution; no CPython, native compiler, native HIA application, or Torch run
is claimed by this source publication.

cases.py fixes27 operand pairs and135 Torch operation attempts. The matrix
includes every valid shift count, signed extrema, invalid count encodings,
permuted/overlapping/zero-stride layouts, rank64, empty dimensions, shared
Storage, identical handles, and incompatible broadcasting. Its separate
integer oracle checks logical values independently of the native implementation.

The joint I64 execution package supplies two fresh cold builds, a separate
fixed actual Torch collector, and the native bridge. The target source commit
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and the observed oracle-wheel build
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e are separate identities. Actual
reference reports must state both. Comparison must retain full logical and
physical bytes, strides, input-owned regions, complete request/response streams,
and rollback observations.

This component covers CPU I64 tensor/tensor no-gradient shifts. Mixed dtype
promotion, Python scalar operands, out/in-place APIs, other integer widths,
device support, and full PyTorch qualification remain separate work.
