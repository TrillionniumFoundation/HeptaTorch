# Next independent layout domain, source analysis only

The frozen actual 2885 image still rejects a legal three-axis injective layout:
shape `(2,2,2)`, element strides `(2,3,4)`, storage offset 1. The relative physical
addresses in logical order are `0,4,3,7,2,6,5,9`; all eight are distinct and a
14-element backing Storage is sufficient including canaries. The existing sorted
stride sufficient test fails at stride 4 after span 5. The 2885 exact fallback
accepts exactly two active axes, so it rejects the third. This is a source-level
prediction until the unchanged numerical observer captures the actual result.

A general sorting/hash map would need mutable temporary storage during geometry
validation. That is unsafe to introduce casually: the existing validator is used
by readonly operations whose entire Owner must remain unchanged. A three-active-
axis exact arithmetic extension can keep geometry validation read only.

Let the three axis extents be m,n,k >= 2 and strides a,b,c > 0. Choose k to be the
smallest extent. The existing count <= 262144 gives k <= 64. First prove the a/b
plane injective with the already used criterion m <= b/g or n <= a/g, where
g = gcd(a,b). Every remaining collision has a nonzero third-coordinate difference;
by swapping the two colliding points, enumerate only d = 1..k-1. A collision exists
iff a*x + b*y = c*d has a solution with |x| <= m-1, |y| <= n-1.

Set M=m-1,N=n-1,u=x+M,v=y+N. The equation is a*u+b*v=T=c*d+a*M+b*N,
with 0<=u<=2*M and 0<=v<=2*N. The complete leaf span bound gives
T <= a*M+b*N+c*(k-1) < 2^29. If T is divisible by g, solve
u == (T/g)*inverse(a/g mod b/g) mod (b/g), with modulus-one handled separately.
Intersect that residue class with
max(0,ceil((T-2*N*b)/a)) <= u <= min(2*M,floor(T/a)).
The first residue in this interval proves a collision; absence for every d proves
injectivity. This is an exact bounded difference-vector test, not a sufficient
stride-order heuristic.

The products in modular reduction are below 2^58, because every active stride,
T and modulus is below 2^29. The interval products 2*N*b are below 2^30; no signed
integer reinterpretation is required. Computing the gcd and inverse once keeps
the predicate to at most 63 difference checks after at most 64 descriptor axes.

For backward storage-offset to logical-index inversion, enumerate z=0..k-1,
require p>=c*z, then solve a*x+b*y=p-c*z using the existing injective two-axis
inverse and bounds. The full three-axis injectivity proof guarantees at most one
valid triple. Keep all physical span checks and reconstruct the target index with
the actual output strides. A private plan can store the three axes, sizes,
strides, output strides and precomputed gcd/inverse once; decoding only reads it.
Worst-case decoding uses 64 two-axis attempts per source element, at most
16,777,216 attempts for the existing element bound. The output allocation,
gradient layout, typed accumulation, Version and marker/hold lifetime behavior
must continue through the frozen original helpers.

This design covers exactly three active axes as a new independently qualified
domain. It does not claim the still more general interleaved domain with four or
more active axes, and it does not change the currently executing frozen 2885 ELF.
