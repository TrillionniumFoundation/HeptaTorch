# Native F16 and BF16 sigmoid over direct views

The public unary operation `3/14` now accepts no-gradient F16 and BF16 tensors
through their actual rank-zero through rank-four strides. The native kernel
widens each input exactly, evaluates the upstream F32 expression
`1 / (1 + exp(-x))` with existing HIA arithmetic, and narrows to the input
dtype. Allocation, layout, traversal, arithmetic and ownership all execute in
the HIA application. It does not call Torch, Python or a host math library.

The complete standalone gate passed against the locked Torch 2.15.0 CPU
wheel's AVX2 path. This is a finite CPU implementation and qualification;
complete upstream schemas, Half differentiation, other devices and the
repository's full system contracts remain open.

## Layout and numerical behavior

Inputs may be scalar, dense, transposed, permuted, gapped, overlapping,
broadcast, singleton or empty aliases. The existing shared descriptor limits
are retained: 262,144 elements per dimension and 16,777,216 elements for a
nonempty tensor. No smaller sigmoid-specific capacity is introduced. The
gate executes a 262,144-element broadcast and retains the exact shared
constructor refusal for a 262,145-element dimension.

For an F16 input NaN, sigmoid flips the sign, sets the quiet bit, and retains
the payload, matching the negation in the upstream expression. BF16 NaNs
produce `0xffff` in complete 32-element vector groups and `0x7fc0` in scalar
tails or scalar traversal. Zero-stride broadcasts can contain both complete
vectors and a scalar tail. The kernel derives this distinction from the
actual input and output iterator geometry, using the existing
`half_mul_inner_extent(s, y, x, y, 0)` and `half_mul_nan_word` helpers.

Positive and negative infinity produce one and zero respectively; both zero
signs produce one half. Finite values use the same F32 arithmetic expression
for every input, with no finite-input lookup table or result-word patches.

## Complete executed qualification

| Observation | Result |
| --- | ---: |
| Numerical and layout cases | 916 |
| Output elements | 970,686 |
| Native versus Torch differences | 0 |
| Actual protocol frames | 19,125 |
| Complete 65,536-word input censuses | 6 |
| Independent real-function checks | 949,336 |
| Original predecessor refusals | 72 |
| Mutation and successful-prefix rollback controls | 2 |
| Actual allocation failures and identical-request recoveries | 2 |
| Shared dimension refusal and rollback controls | 2 |
| Retained non-Half dispatch controls | 2 |
| Clean native transports | 7 |
| Native dependency rejection controls | 83 |
| Original independent oracle provenance checks | 11 |

The six censuses check every encoding of each dtype exactly once in contiguous
vectors, gapped scalar traversal, and noncoalescible rows of 31 elements. They
are counted from actual serialized input words. Additional cases include all
rank-four dense and gapped axis permutations; NaN payloads; vector-boundary
lengths; shared-version mutation; root, view and output lifetime independence;
stale handles; and exact logical and physical output bytes and geometry.

An independent 100-digit Decimal calculation chooses the sixteen inputs
nearest an output rounding midpoint for each dtype. These repeat at lengths
1, 31, 32 and 33 with strides 0, 1 and 2. Other inputs surround real sigmoid
range boundaries and the independently derived F32 exponential-overflow
boundary. Every native/Torch comparison remains exact.

### Real-function observations

There are 2,094 occurrences of fifteen distinct inputs where the observed
Torch computation differs from direct rounding of the real sigmoid. Seven
F16 inputs differ by one target word after intermediate F32 arithmetic:
`0x1a00`, `0x1f00`, `0x2180`, `0x9f80`, `0xa140`, `0xa1c0`, and `0xb13f`.
The eight BF16 inputs from -89 through -92.5 produce zero because the
intermediate F32 exponential overflows; the real sigmoid would still round to
a nonzero BF16 subnormal. Every occurrence and both output words are retained
in the original report. These observations neither change the native/Torch
comparison nor grant correctly rounded real-function qualification.

## Source and build identity

The unchanged 858-function source is extended only with the existing
empty-F32 and direct-Half view constructors to make the actual 861-function
predecessor. That predecessor still refuses Half sigmoid. This extension
validates forty native dependencies, saves the old unary dispatcher, and adds
three functions. Removing that suffix and restoring the dispatcher recovers
the complete predecessor byte for byte. All unrelated bodies remain intact.

The 864-function candidate was cold-built twice into sixteen objects. Every
object and the resulting ELF matched; no application object was reused.

| Object | SHA-256 |
| --- | --- |
| Fixed858 source | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Actual predecessor source | `9eb22be0b23ccd48b3c98a66982232111a5c2384182f870951b8fb1acd98f0ae` |
| Final source | `96bae7985edc7ce2bea76da9a05046dc7d5245bb28eb6e405ecc298f1a5fdf0c` |
| Final ELF | `814221c4a8cb8977c1571b7b314c6eab40e1beee99ddb8c820cd5a87040abbbb` |

`project.apply_extension(parent)` admits independent extensions with identical
dependencies. `qualify.run(args, source_admission=None)` permits a separately
proved common image while keeping the complete numerical, lifetime, original
refusal and resource matrix.

## Reproduce and read the complete execution

The [fresh execution receipt](execution.json) binds the source, both complete
cold builds, all 916 numerical/layout cases, the six complete input-encoding
censuses, all allocation and mutation controls, and exact Torch comparisons.
The [complete archive](evidence/revalidation-20261206/manifest.json) retains the
native objects, ELF images, original observer inputs and all executed streams.
It also retains the independent real-function differences described above.

```sh
python3 -I -S -B tools/current_runtime/half_sigmoid/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/locked-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-sigmoid-run
```

Read and check every archive part and member, without extracting or executing
archive contents:

```sh
python3 -I -S -B tools/current_runtime/half_sigmoid/evidence/revalidation-20261206/verify_archive.py
```

The complete source and image gate must run before the scoped result is
attributed to a changed build.
