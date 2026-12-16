# Existing comparison entry extended with private Int32 input

The eight64-bit words of an ordinary request remain:

| Word | Meaning |
| --- | --- |
|0|opcode153|
|1|version1|
|2|action1eq,2ne,3lt,4le,5gt,6ge|
|3|left tensor handle|
|4|right tensor handle|
|5|reserved0|
|6|reserved0|
|7|reserved0|

The full original command validates version, action and reserved fields,
then looks up both public handles in the original order. Its one changed
callee selects private Int32 comparisons only when the left tensor's dtype
is7. The private tensor function requires both operands to satisfy the
complete existing Int32/no-gradient admission. All other left dtypes follow
the complete original I64 path, including its original refusals.

Int32 data is the original raw little-endian32-bit two's-complement word.
eq/ne compare raw words. lt/le/gt/ge compare unsigned keys obtained by XOR
with2147483648. This maps INT32_MIN through INT32_MAX in signed order without
float conversion or a64-bit sign-extension ambiguity. The output is a
new Bool tensor, dtype1, with one-byte0/1 values. It uses the original
Bool store, publication, metadata and release machinery.

Broadcasting, rank0 through64, singleton and zero strides, permitted
noncontiguous and offset descriptors, empty axes and full64-bit geometry
keep their existing complete implementations. The raw four-byte operand
layout ordering is reused from the unchanged current F32-named helpers;
those helpers perform no floating arithmetic. The Bool output layout is
still one-byte based. A nonempty output is subject to the original2**24
element bound. Large empty geometries retain the existing explicit
arithmetic and descriptor admission, without narrowing wire fields.

The complete original response emitter and all original status ordering
are unchanged. Successful comparison does not mutate either input.
Allocation, shape, type, handle and format failures must preserve the
original whole Owner atomicity. A source-only check does not prove that
behavior at runtime; fresh same-image native/reference/replay/resource
gates remain required.
