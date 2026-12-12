# Singleton-axis I64 reduction copy

This independent layer changes only rankn_i64_dims_fill in the exact1409 aggregate
5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642.
It keeps the entire old general fill body under rankn_i64_dims_previous_fill.
The new wrapper and helper add no allocation, ownership transfer, Version change,
response encoding, admission exception, resource limit, or public opcode.

## Reached domain and equivalence

The existing public152 command still normalizes and validates every axis, handles
negative axes and duplicates as before, and calls the unchanged tensor constructor.
That constructor still performs original I64/noAD admission and selected-empty
min/max refusal before geometry allocation; it builds the exact output shape and
checked canonical strides, allocates an independent result, calls fill, and finally
validates the complete result descriptor. Those complete functions are unchanged.

Only actions sum1/amin3/amax4 with positive equal source/result numel reach the new
helper. For positive integer extents, source numel equals the product of unreduced
extents times the product of reduced extents. Result numel is the product of the
unreduced extents whether keepdim is true or false. Equality therefore makes the
product of reduced extents one, and every selected extent is one. The helper also
checks each selected extent explicitly; a non-singleton axis delegates to the
original fill. Deleting or retaining size-one axes preserves C logical index order:
the old output_index for every input index is exactly that same index. Each result
receives one input word. The original sum zero seed plus one I64 word, signed amin
maximum seed and one word, and signed amax minimum seed and one word each reproduce
that word bit-for-bit, including both signed extremes and wrapping representations.
The old general loop remains responsible for empty or actual many-to-one reductions.

## Address and ownership obligations

Both complete descriptors are validated after all original allocations have finished.
The original I64/noAD admission is also checked once for each. This covers rank,
inline/extended union, private geometry hold identity/length, signed nonnegative
geometry domain, shape-product bounds, complete Storage/Version bindings and actual
data offset/range. Cached geometry/data addresses are obtained only after those
checks. No called path inside either write loop allocates or changes slots, Storage
or geometry, so those addresses cannot be invalidated by relocation in the loop.

The result must have exact canonical strides for every axis, including singleton
axes; checked positive extent multiplication must equal the input count. The result
has offset0 and exactly count available I64 elements, and its Storage differs from
the source Storage. These checks do not replace original construction or the original
final descriptor validation. The original constructor still supplies a fresh Tensor,
Storage and Version. No metadata/Version fields are written by this layer.

For general valid input layouts, each input offset is obtained from the original
rankn_checked_linear_offset against the original actual available element count;
the nonzero encoding is checked before subtraction and byte addressing. The source
logical word is loaded through original getw and stored through original putw at the
canonical result offset. Original typed_store(width8) and putw write the identical
eight little-endian bytes; putw's returned word is not mistaken for success/failure.
The wrapper reports success only after completing every output word.

If every input stride is zero, every valid coordinate has relative offset zero.
Positive input capacity and the already validated descriptor justify a single getw,
followed by one write of that exact word at each fresh result index. This does not
cache across allocation. Empty outputs never enter either copy loop.

## Failure and resource boundary

Every original public validation, allocation order, allocation error and Owner trial
transaction is preserved. No output is published on error. New internal checks
reject with existing invariant status9; original format refusal remains status7.
The general path is retained byte-for-byte except its declared function name.
No RLIMIT, maximum128MiB request, 120second response deadline, outer1800 budget,
1MiB response cap, or512MiB full-Owner capture cap is changed.

The original resource12 v2 job db47 remains FAIL: seven prior roles completed,
then the maximum128MiB recovery request produced no response within120seconds.
The complete pressure request had already returned3 with identical whole Owner.
This source layer has no native qualification or runtime speed claim until its own
reviewed build and exact new-image request are actually executed. It does not reuse
the seven old roles as qualification for a new image. The next proposed native check
is the original maximum request only; a separate retained failed transcript remains
the source of its exact request body and independently captured Torch bytes.
