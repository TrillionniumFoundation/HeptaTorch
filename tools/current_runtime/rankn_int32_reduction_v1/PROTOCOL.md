# Signed Int32 reductions: opcode 60016, version 1

The existing HTORCH03 packet carries one 64-byte command:

```text
[60016, 1, action, input_handle, dtype, dimension_count, dimensions_offset, keepdim]
```

The complete reconstructed parent is the binary/triangular-AD2384 image.
Composition scans every complete inherited HIA function for opcode60016 before
changing the router or appending source. A collision is a hard error. The
whole parent dispatcher is retained under a private declaration alias.
Every existing148/151/152 function, header, dtype restriction, response and
refusal remains byte-identical.

## Input, dimensions and output types

The input must be a live public CPU Int32 Tensor, dtype7 and width4, admitted
by the complete existing rank-N lookup and private Int32 view policy, with
no gradient-data or requires-grad state. The inherited rank0–64, nonnegative
stride, offset, dimension, element-count and storage limits remain unchanged.
Broadcast, permuted, gapped, overlapping, singleton and bounded-offset inputs
are read using their actual geometry and complete live Storage capacity.

| Word | Meaning |
| --- | --- |
| action1 | sum |
| action2 | prod |
| action3 | amin |
| action4 | amax |
| dtype0 | Infer the ordinary result dtype |
| dtype2 | Explicit Int64; valid only for sum/prod |
| dtype7 | Explicit Int32; valid only for sum/prod |
| dimension_count=18446744073709551615 | No dimension argument; offset must be0 |
| dimension_count=0 | Empty dimension tuple; offset must be0 |
| dimension_count=1..64 | That many signed64 dimension words at the payload offset |
| keepdim | Exactly0 or1 |

Default sum/prod return Int64, dtype2 and width8. Default amin/amax return
Int32, dtype7 and width4. Extrema have no dtype override in the upstream API;
their dtype word must be0. Other explicit dtypes are outside this finite entry
and return a format refusal. dtype0 is the inference token, not an explicit
floating dtype request.

Sum, amin and amax accept all three dimension forms. Both an omitted dimension
and an empty tuple reduce every axis. Nonempty lists normalize negative axes
and reject duplicates, including0/-rank and scalar0/-1 aliases. A scalar accepts
only0 or-1 in a one-element list and remains rank0 for either keepdim value.
On rank64, mask shifts never exceed63.

Prod accepts an omitted dimension with keepdim0, or exactly one dimension with
either keepdim value. An empty tuple, multiple dimensions or omitted-dimension
keepdim1 returns status7. The wire does not invent an upstream dimension-list
prod overload. For the omitted form the actual reference calls torch.prod(x);
for the one-axis form it calls torch.prod(x, dim=axis, keepdim=...).

## Arithmetic and emptiness

Four-byte input values are sign-extended before an Int64 accumulation.
Sum/product arithmetic uses wrapping64-bit operations for an Int64 output.
For explicit Int32 output, each update is reduced modulo2^32 and then read
back as signed32 for the next update. Integer addition and multiplication
are associative modulo the destination width. Extrema use signed comparisons,
including INT32_MIN and INT32_MAX, and produce fresh Int32 outputs.

Empty sum and product reductions initialize each output element to0 and1,
respectively. An empty selected dimension makes amin/amax invalid with status2,
including when an unselected empty dimension would also make the result empty.
If all selected dimensions are nonempty and an unselected dimension is empty,
the output is empty. Empty inputs are never loaded.

The unchanged zero-aware output-count check enforces the inherited16,777,216
nonzero output bound. Canonical element strides must fit signed64 even for a
zero-element result. Geometry words and all dimension payloads remain64-bit;
narrow data words never narrow geometry arithmetic.

## Ownership, errors and transaction order

Each successful result has a fresh Tensor, data Storage and Version, offset0,
canonical C strides, Version0, and no gradient or view edge. Rank above4 uses
the original independent geometry hold. The result survives release of every
input handle and alias. Complete input-owned metadata and physical bytes are
unchanged.

Version, action, dtype and keepdim are validated before lookup. Unsupported
fields return status7. A count outside0..64, excluding the omitted-dimension
sentinel, returns status2. Invalid prod dimension form returns status7.
A nonempty dimension payload must be aligned, after the entire command table,
and completely within the packet. Missing, malformed or unexpected payloads
return status7 before input lookup.

The original lookup then handles stale/wrong-kind/missing public handles
(status1) and inconsistent internal relationships (status9). A valid operand
of another dtype or with gradient state returns status7. Axis errors and
selected-empty extrema return status2 before output allocation. Geometry
allocation can precede later output-count/stride checks. Native allocation
failure retains status3. Unexpected internal addressing/construction failure
retains status9 and does not replace an already recorded error.

Success returns the ordinary no-payload response:

```text
[60016, 0, fresh_result_handle, 0]
```

Use the existing147 interface to query, read, copy, alias and release the result.
Request-local handles work through the unchanged created-result publication
helper. Any failed packet exports zero response records and preserves the
complete committed Owner, including a successful earlier allocation, mutation,
alias or release in the same packet.

## Scope and actual qualification

This is an integral CPU, no-gradient entry. Floating/complex dtype overrides,
out/in-place forms, autograd and device execution remain separate.
The source layer executes neither native nor Torch and transfers no old PASS.
The exact successor must cold-build and run all original I64 all-axis,
single-axis and multi-axis matrices and their original physical/recovery gates,
plus the full new Int32 promotion/override/axis/empty/overflow matrix against
fresh observations from the fixed official Torch2.15.0 CPU wheel.
