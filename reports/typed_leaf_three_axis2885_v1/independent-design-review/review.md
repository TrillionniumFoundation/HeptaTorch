# Independent review of the proposed three-axis layout

## Result and exact scope

The proposed positive-stride, exactly-three-active-axis injectivity criterion is
mathematically exact under the stated complete descriptor, count and span
preconditions. The proposed coordinate decoder is exact when the axis selection
and pair swap carry the original target-coordinate weights with them.

This review did not compile or execute a new HIA kernel, run PyTorch, allocate a
tensor, or establish an Owner/lifetime/Version result. The implementation, actual
reference comparisons and all original native gates remain separate obligations.
Four or more active axes remain outside this proposed new domain. Empty tensors,
singleton axes and the old marker paths must continue through the original
complete implementations.

The independent integer program was executed to completion with exit code 0,
stdout and stderr at EOF, and an empty stderr. It compared 110,592 geometries
whose three extents range independently over 2..5 and whose three strides range
independently over 1..12, plus 30 explicitly listed large or permuted geometries.
It directly enumerated 6,314,748 logical addresses, accepted 21,066 geometries and
rejected 89,556. Every rejection has an independently verified pair of distinct
in-bounds coordinates with the same address. Across accepted cases it checked
1,074,432 physical probes, including 574,704 holes or out-of-domain probes, and
the exact logical index and all three reconstructed coordinates.

For the complete small Cartesian domain, every physical offset from zero through
the selected available extent was checked, including all interior holes. Large
examples record their precise probe coverage in report.json. In particular, the
six count-cap geometries with strides permuted from (2000003,3000017,3500021)
were rejected with actual collision witnesses; this is not a count-cap accepted
decoder or native performance test. The largest observed modular multiplication
was 192153581058872670, below 2^58 = 288230376151711744.

The first execution remains a failed execution. Its final added positive control
used available=24 for shape (3,3,2), strides (4,6,9), whose span is 29. The complete
span guard correctly rejected it. The second execution changed exactly that
literal to 34, with a complete byte-for-byte inverse to the first source. Both
original failed source and report are retained. No production function or
mathematical predicate was changed by that correction.

## Assumptions that must precede the arithmetic

Let m,n,k be the three active extents and a,b,c their positive element strides.
Each active extent is at least 2. The original descriptor admission must already
establish, without wrapping, count = m*n*k <= 262144 and

    span = a*(m-1) + b*(n-1) + c*(k-1) < available <= 2^29.

These are complete tensor-domain premises, not conclusions to infer from a
wrapped product or partial sum. The original dtype, storage offset, owner row,
rank <= 64, full storage span and allocation checks remain necessary. A plan
decoder must validate or inherit those exact checked premises before its first
division, modulo operation or product that relies on these bounds.

Choose an axis with minimum extent as k. Then k^3 <= m*n*k <= 262144 = 64^3, so
2 <= k <= 64. This selection does not discard an otherwise admissible tensor
inside the count cap. Ties may use a deterministic rule. Carry each selected
physical stride and its target-coordinate weight together.

## Exact two-axis prerequisite

Let g = gcd(a,b), A=a/g and B=b/g. The nonzero integer solutions of a*x+b*y=0
are multiples of (B,-A). A collision inside the m-by-n plane exists exactly when
B <= m-1 and A <= n-1. Therefore the plane is injective exactly when

    m <= B or n <= A.

If this fails, the three-axis tensor is already noninjective at equal third
coordinates. If it succeeds, exchange the two plane axes when necessary so
m <= B. This exchange must also exchange their target-coordinate weights. Since
m >= 2, the oriented internal path has B >= 2. It therefore never needs to take
an inverse modulo one. The independent model deliberately also exercises an
unoriented congruence representation, including modulus-one cases; the algebra
above justifies the production orientation and the removal of that internal
special case.

## Exact three-axis collision criterion

After the plane is known injective, every remaining collision has unequal third
coordinates. Exchange the two colliding points to make their third-coordinate
difference d positive. It suffices and is necessary to examine d=1..k-1 and ask
whether

    a*x + b*y = c*d,  -(m-1) <= x <= m-1,  -(n-1) <= y <= n-1.

Every such bounded difference vector can be realized by two actual coordinates:
use the positive and negative parts of x and y in the two points and third
coordinates 0 and d. Thus this difference test has no false collision witnesses.

Write M=m-1, N=n-1, u=x+M, v=y+N and T=c*d+a*M+b*N. The equation becomes

    a*u+b*v=T,  0<=u<=2*M,  0<=v<=2*N.

If T is not divisible by g, no solution exists for this d. This divisibility
check is essential: integer-dividing T by g without it can reject legal layouts.
For example, shape (3,3,2) with strides (4,6,9) has g=2 and T=29 for d=1, so its
two planes cannot intersect.

When T is divisible by g, coprimality of A and B gives exactly the residue class

    u = r modulo B,  r = ((T/g) * inverse(A modulo B)) modulo B.

Eliminating v gives the complete interval

    L = max(0, ceil((T-2*N*b)/a)),
    U = min(2*M, floor(T/a)).

If L>U there is no solution. Otherwise the first member of that residue class at
or above L is

    first = L + ((r + B - (L modulo B)) modulo B).

A collision exists exactly when first<=U. The corresponding v=(T-a*first)/b is
an integer in [0,2*N]. Absence of a collision for all d proves injectivity.

## Unsigned arithmetic and capacity bounds

Because 1<=d<=k-1, T<=span<2^29. Every active stride is itself below 2^29 because
its extent is at least two and the complete span is bounded. Hence g>=1,
1<=A,B<2^29, inverse<B and both congruence products are below 2^58.

The complete plane extents a*M and b*N are below 2^29, so 2*a*M and 2*b*N are
below 2^30. To compute L in unsigned HIA, first branch on T<=2*N*b and set L=0
there; only subtract when T>2*N*b. The usual nonnegative ceil numerator plus a-1
is below 2^30. After rejecting L>U, compute the first residue using r+B-(L%B),
whose operands give 0<=r+B-(L%B)<2*B<2^30. Do not directly compute unsigned r-L.
These bounds prevent overflow before an acceptance test; they are not merely
bounds on values that happen to be accepted afterward.

For the pair decoder, require p>=c*z before subtracting. Since z<k, c*z<=span.
For an in-domain p<available, q=p-c*z remains below 2^29; q/g times inverse is
below 2^58. Before any modulo/division, establish g>0 and B>=2 and the exact
relationships a%g=b%g=0, B=b/g, and the inverse identity. Recomputing the gcd is
also sufficient if the stored plan is not independently trusted. Validate the
extent/product prerequisites before using m*n*k as a count check.

## Coordinate inversion

For each z in 0..k-1 with p>=c*z, solve a*x+b*y=q=p-c*z. Divisibility by g is
again necessary. In the oriented plane m<=B, the residue

    x = ((q/g) * inverse(A modulo B)) modulo B

is the only possible x in [0,m-1]. Reject x>=m, reject a*x>q, and require
(q-a*x)%b=0 and y=(q-a*x)/b<n. A valid result reconstructs the target index from
the original weights, with all axis permutations and pair swaps accounted for.
The full injectivity proof gives at most one valid triple. Index+1 is nonzero for
all legitimate coordinates and remains <=count<=262144; zero can represent a
hole. The decoder performs at most 64 pair attempts per source element, or at
most 16,777,216 attempts at the element cap per decoding phase. This is an
operation-count bound, not a measured native runtime bound.

## Proposed private plan and remaining implementation checks

The proposed marker-66 plan consists of exactly 16 words, 128 bytes:

    tag, a, m, weight_a, b, n, weight_b, c, k, weight_c,
    g, B, inverse, available, count, reserved_zero.

Its final word begins at byte 120 and ends at byte 128. This layout itself is
consistent. The actual HIA must still prove the allocation is exactly 128 bytes,
all fields are initialized, every field access is within it, and the old Hold
release paths release that exact private allocation on success and failure.
Readonly validation and coordinate decoding must remain free of persistent
Owner writes and new allocations. The previous complete marker<=64 and marker65
implementations should remain whole aliases. Existing dtype conversions,
gradient allocation/layout, Version, retained gradients, public references,
transaction rollback and cleanup must retain their full original assertions.
This mathematical review cannot substitute for those source and native checks.

## Reproduction and source identities

Run model.py using Python with -I -S -B. run-model.py records the complete stdout,
stderr and process termination for the corrected execution. report.json records
the ordered stream digest, exact bounded population and each additional large
or permuted case. The model source before and after the completed execution is
identical, SHA256 8e449fcb3ecdd70fc6496423857668a6b7642e1ccd56da80b0910091be06eae9.
The first source has SHA256
1ecf0e691d144eab20fa0f905964ca01a69ff9bb7078bf54ccc3b058553b5235. The correction
record binds both complete sources and the original failure report.
