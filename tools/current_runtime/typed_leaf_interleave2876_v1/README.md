# Exact two-axis interleaved leaf mapping over actual2876

This candidate adds exact injective mapping for Half/BF16 leaves with two
nonsingleton positive-stride axes, including singleton padding through rank64.
It preserves the complete actual2876 source as three original-body aliases and
unchanged remaining functions. The candidate has 2,885 HIA functions: three
changed entry helpers, six new arithmetic/geometry helpers, and three aliases.

The fixed aggregate is 9,417,336 bytes with SHA256
`68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071`.
The complete parent is 9,389,554 bytes with SHA256
`66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95`.

## Address mapping

For active dimensions of sizes `m,n` and strides `a,b`, let `g=gcd(a,b)`.
Every nonzero collision difference is a multiple of `(b/g,-a/g)`, so the
layout is injective exactly when `m <= b/g` or `n <= a/g`. The new path
requires all original dtype, shape, descriptor, Storage, Version and Owner
conditions, at most 262144 logical elements, and the complete actual storage
span. More than two interleaved active axes and overlapping input leaves
remain outside this increment.

The plan chooses an axis whose extent fits its modular period. For that
orientation, it solves `x = ((offset/g) * inverse(a/g mod b/g)) mod (b/g)`,
then independently checks divisibility, both coordinate bounds, the remaining
physical offset, and the complete output bound. The other axis supplies `y`.
The destination is `x * output_stride_a + y * output_stride_b`; physical
storage offsets are never used directly as logical output indices.

## Integer and ownership bounds

The original live Storage bound is 1 GiB, so the two-byte typed available
element count is at most `2^29`. Active source strides and physical offsets
are strictly below that count. The modular products are therefore below
`2^58`. The eagerly computed pre-guard `x * source_stride` also has the
`2^58` bound. After `x < axis_size` is established, its bound tightens to
`2^47`; each accepted coordinate-by-target-stride product is below `2^36`.
The frozen v1 source-admission field for coordinate products means this
accepted-coordinate bound. See the explicit scope correction and rejected-hole
witness in `reports/typed_leaf_interleave2885_source_v1/`. Euclid's coefficient updates
select an explicit modular subtraction that remains in `[0,mod)`; no signed
coefficient is reinterpreted as an unbounded unsigned multiplier.

The modular inverse is computed once in a 96-byte private plan. The plan
contains its marker, both active axes and output strides, gcd, modulus,
inverse, actual available storage length, and logical element count. Its
original Hold is returned through the unchanged allocator convention and is
released by the existing successful VJP path. The new geometry and decoder
perform no allocation or state writes. There is no intermediate graph
collection. Original trial rollback and allocator retry remain in place.

The former sorted-stride geometry, plan and greedy decoder remain complete
aliases and handle every previously accepted path. Float reductions,
per-axis typed intermediates, gradient allocation, initial Version policy,
retained gradients and release primitives are unchanged.

## Evidence scope

The complete source inverse, all 2,885 SSA functions and blocks, new call
arities, and the complete acyclic call graph have passed source validation.
An independent address-enumeration model checked 28,224 small geometries,
including 4,650 overlapping geometries that were rejected, and 3,323,389
visible/hole/boundary addresses. These are source and integer-model results.

The original layout24 observer is independently preserved by a complete
source inverse for a new four-session diagnostic: two dtypes, identity and
direct-view routes, shape `(3,2)`, strides `(2,3)`, offset1. All original
numerical, Version, physical Storage, retained-reference, full Owner and
eight-table cleanup assertions remain. Actual native evidence is recorded
separately; earlier actual2876 qualification is never transferred to this
candidate, and this increment does not assert a full PyTorch rewrite.

## Actual cold build

The separate complete cold build and artifact reader passed with 55 objects,
56 native compiler/linker processes, 15 complete inputs and three outer
processes. The 10,842,112-byte ELF has SHA256
`42c89d47d9e7f75226b8bd3825b7ddb23454cba4c10ff3d08a790c5969977e02`.
All 340 original files (136,856,859 bytes) are saved in the Library checkpoint
recorded under `reports/typed_leaf_interleave2885_cold_v1/`. This cold result
does not establish numerical qualification. The earlier original816 run on
2876 and the four-case fresh-reference/baseline diagnostic retain their
original desktop job identities until authoritative terminal recovery.

The source generator and fixture deriver accept `--output NEW_DIRECTORY` and
reproduce the exact frozen HIA and fixture bytes. Their original execution
sources and complete inverse are retained with the source evidence.

## Actual new32 lifecycle result

A separate population of eight interleaved geometries, two dtypes and two
identity/direct-view routes passed all32 native sessions and96 backwards on
the same `42c89d47...` ELF. It covers both modular-plan orientations, gcd2
strides, singleton padding at ranks3 and5, and rank64. The complete original
layout24 numerical, Version, physical leaf/gradient Storage, held-gradient,
clear and eight-table cleanup observer is preserved by an exact byte inverse.
The original reference and native supervisors retain their complete assertions.

The fixed Torch wheel and all three loaded files were independently verified
before and after a fresh32 reference. Actual native execution produced1344
frames and5088 full Owner observations (3534265344 logical bytes); all1201
unique Owner originals (838828800 uncompressed bytes) were read through SHA,
gzip CRC and EOF. The full55-object cold reader passed unchanged before and
after. Both native child and outer supervisor exited0 with complete streams
and empty stderr. The1411 original files are preserved in the complete32
Library checkpoint recorded under `reports/typed_leaf_interleave32_native_v1/`.

This new32 result does not replace the original24 or816 inherited populations.
The separately launched desktop2876 tasks keep their original UNKNOWN state
until their authoritative terminals can be recovered. Layouts with more than
two interleaved nonsingleton axes remain outside this increment.
