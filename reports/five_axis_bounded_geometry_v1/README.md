# Independent bounded mathematics for five active axes

The complete JavaScript expression in `model.js` was actually evaluated in the
functions.exec V8 runtime. The result contains every shape-family census and
three directed negative controls. It does not execute HIA, Torch, or a native
application.

## Exact finite comparison

For all 32 shapes in `{2,3}^5` and all 16,807 stride vectors in
`{1,2,3,4,8,16,32}^5`, the model compares complete direct address enumeration
against an oriented two-axis bounded congruence solver plus the complete
half-space of differences on the three smallest axes. All 537,824 layouts
agree: 5,280 are unique and 532,544 overlap.

The retained pair solver receives `pair_base + abs(plane_difference)`.
The half-space includes zero sums produced by nonzero plane differences and
negative middle-axis differences when the outer difference is positive.

Two directed controls expose those omissions:

- All extents 2 and strides `(2,3,5,16,32)` overlap because `2+3=5`.
  Skipping a zero plane sum incorrectly accepts this layout.
- All extents 2 and strides `(2,5,6,101,102)` overlap because `101+6=102+5`.
  Omitting the negative middle-axis range incorrectly accepts this layout.

The proposed nonoverlapping case `(2,3,4,8,16)` with all extents 2 is also
checked by direct complete address enumeration.

## Complete dimension bound

For ordered extents `a <= b <= c <= d <= e`, write `P = abc` and `N = abcde`.
Then `P^2 <= c^6 <= (de)^3`, hence `P^5 <= N^3`.
Enumerating every integer triple satisfying `abc*c*c <= 262144` covers every
possible choice of the three smallest extents under the original count cap.

There are 840 feasible triples. The largest plane product is 1,728 and the
largest half-difference population is 6,083, both at the triple `(12,12,12)`.
The planned bounds of 2,048 decoding planes and fewer than 8,192 difference
vectors therefore cover the whole bounded count domain.

## Lossless fixed-size plan fields

All 262,144 unsigned 18-bit values are exercised in five simultaneous weight
fields. Three fields occupy 54 bits of the first word and two occupy 36 bits
of the second word. Every field decodes exactly, retaining the existing
20-word / 160-byte plan layout. A 17-bit mask is rejected using the legal
logical weight 131,072.

These are independent mathematical and representation checks. Qualification
of the generated HIA bodies, actual machine code, Torch reference, and original
816 cases requires their own complete executions and remains separate.
