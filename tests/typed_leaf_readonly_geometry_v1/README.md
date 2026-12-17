# Exact read-only bounded-difference geometry

This decision procedure replaces the need to allocate and sort a temporary map during general-rank geometry admission. The frozen 2925 implementation allocated and freed a map during a retained query; the actual native observation found changed Storage and Hold generation words even though state word 80 was restored. The implementation and its original failure remain a separate frozen version. This document establishes the mathematical replacement; native Owner behavior requires a new complete native gate.

## Same admitted domain

Use the unchanged domain validator first: rank 1 through 64, positive dimensions, product at most 262144, positive strides on active axes, nonnegative signed-64 strides on singleton axes, and complete physical span below an available window of at most 2^29. Singleton axes contribute no difference and may be ignored. There are at most 18 active axes because their dimensions are at least two.

The map is injective exactly when the only vector of bounded integer differences satisfying sum(delta_i * stride_i) = 0 is the all-zero vector. Each delta_i is between -(dimension_i-1) and dimension_i-1. This equivalence follows by subtracting any two logical coordinates; conversely each bounded difference is realizable by two coordinates in that same box.

## Eliminate two axes exactly

Choose the two largest active dimensions, retaining their own strides, and call them (m,a) and (n,b). Set g = gcd(a,b). The two-axis submap is injective exactly when m <= b/g or n <= a/g: every nonzero solution of a*x + b*y = 0 has x a multiple of b/g and y the corresponding opposite multiple of a/g. A collision in this submap is already a collision of the complete map.

Orient the pair so that m <= b/g. The modulus b/g is then at least two. The modular inverse of a/g exists because these two reduced strides are coprime. For any target T, the existing complete pair solver decides whether a*x+b*y=T with 0 <= x <= 2(m-1) and 0 <= y <= 2(n-1). Its interval is

    L = max(0, ceil((T - 2(n-1)b) / a))
    U = min(2(m-1), floor(T / a)).

There is a solution exactly when T is divisible by g and the residue ((T/g) * inverse(a/g)) modulo b/g has a representative in [L,U]. The model compares this solver with direct bounded integer enumeration in 24,774 actual cases.

## Enumerate one half of the remaining differences

For every other active dimension d_i, use the odd radix r_i=2d_i-1 and digit z_i=delta_i+d_i-1. A single mixed-radix integer encodes every bounded remaining difference. Let D be the product of these radices. The all-zero difference has index (D-1)/2; negating every difference sends index j to D-1-j. Thus indices (D+1)/2 through D-1 contain exactly one of each nonzero opposite pair. This is an integer identity for arbitrary unequal dimensions, not an ordering assumption about physical strides.

For each index, obtain its digits by division and remainder, reading the original descriptor. Compute t as the absolute value of sum(z_i*stride_i) minus the remaining span. Let P=(m-1)a+(n-1)b. A complete collision exists for this nonzero remaining difference exactly when the two-axis solver accepts T=P+t. Taking the absolute value is sound because the pair's difference box is symmetric. It is essential to retain negative weighted differences and to omit the center index. If the remaining difference itself has zero weighted sum, T=P correctly detects that collision.

For zero or one active axis, positive strides imply injectivity directly. With exactly two active axes, D=1 and the loop is empty after the exact pair check. These cases do not require an artificial rank reduction or a smaller element limit.

## Integer and work bounds

Every partial weighted sum is nonnegative and at most twice the original span, below 2^30. T is at most the original complete span, below 2^29. The pair solver's multiplication of a reduced target by the modular inverse is below 2^58, so it fits unsigned 64-bit arithmetic.

After removing two active axes, the product of remaining dimensions is at most 65536. For every real x >= 2, 2x-1 <= x^log2(3): the difference is zero at two and has positive increasing derivative thereafter. Therefore D <= 65536^log2(3) = 3^16 = 43,046,721. The loop uses at most 21,523,360 half-space candidates. This bound does not introduce an additional rejection cap. The exact worst-case 18-active-axis traversal has not been executed in this model run; its runtime is not inferred from the smaller cases.

The intended HIA implementation keeps loop indices, sums, pair parameters and descriptor offsets in scalar values and reads the original descriptor. It calls no map allocator, sorter, Hold release or generation writer. This source-level intention does not replace the original whole-Owner numerical gate.

## Actual independent verification

The isolated Python execution completed in 13.742217311999411 seconds with exit 0. It compared 62,196 layouts, including 7,256,603 logical Cartesian points, and found 1,610 injective layouts and 60,586 colliding layouts. These decisions used 212,957 pair queries; every complete geometry decision matched the independent Cartesian definition. The report contains every rank from one through 64, a complete 262144-element case, the maximum physical window, and four complete mutant counterexamples: skipping pair collisions, retaining the zero difference, skipping the final difference, and discarding negative weighted differences.

The independent Cartesian oracle is the unchanged 12,108-byte source with SHA-256 `7f64597b2b16f2b80b37f73e817e205ef6b4c5f15793b785630983925e94a26b`. The source and all numerical model results are published together. HIA execution, native execution, Torch comparison and actual Owner qualification are all explicitly false in this report.

```sh
python -I -S -B tests/typed_leaf_readonly_geometry_v1/oracle.py --original-oracle tests/typed_leaf_general2912_source_controls_v1/independent-integer-oracle.py --output /new/readonly-geometry-proof
```
