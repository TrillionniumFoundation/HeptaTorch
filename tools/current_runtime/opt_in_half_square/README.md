# Native F16 and BF16 square

The HIA extension implements out-of-place CPU `square` on wire command
`3/16` for F16 and BF16 tensors. It supplies the native numerical kernel,
logical tensor traversal, output layout, and ownership behavior. The runtime
executes no Python, Torch, SLEEF, or host math call for this operation.

## Numerical semantics

Finite inputs are widened exactly to F32, squared by the existing HIA
floating-point multiplication kernel, and rounded to the target Half format.
The observer separately squares integer significands and rounds the exact
binary result to nearest, ties to even. Every finite output in the recorded matrix is checked
against this independent calculation before comparison with native output.
Positive and negative zero both square to positive zero; either infinity
squares to positive infinity.

NaN behavior follows the pinned AVX2 reference. F16 vector blocks produce
`0xffff`; scalar tails preserve the original sign and payload while setting
quiet bit `0x0200`. BF16 vector blocks produce `0xffff`, while scalar tails
produce `0x7fc0`. The kernel determines this block/tail distinction from the
actual contiguous iterator extent and output physical position, including
dense permutations whose logical traversal order differs from storage order.

This distinction is required by the actual reference implementation. The
pinned PyTorch [PowKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/PowKernel.cpp)
uses the general power path for F16; BF16 has a specialized square path.
The reference-only probe in [oracle-profile.json](oracle-profile.json)
compares `torch.square(x)` with `x*x` over every encoding and demonstrates
why a direct Half multiplication alias is insufficient. Native acceptance
comes from the separate executable qualification below.

## Executed qualification

The complete CI entrypoint passed **4,604 cases / 806,422 elements**.
There are 374 complete ownership/lifetime cases and
4,230 scalar-tail batches. All 374
original-parent refusal and successful-prefix rollback controls passed,
as did both physical allocation-failure/recovery controls and all eight
retained-operation comparisons. The independent integer calculation checked
609,734 non-NaN outputs. All eleven locked-oracle
provenance conditions passed.

Both cold builds regenerated all sixteen native object files and produced
identical objects and ELF. Source SHA-256 is
`70bd8783a4133dbacd8308922fcff58f091d1b803328b6bd324202edb07f0846`;
ELF SHA-256 is
`9ec399f612d5911cc2c981cea00f4cbb557bb2615c7c2ed8746b881646b770be`.
[execution.json](execution.json) binds the actual full CI, original process
receipts, complete case ledger, raw oracle streams and native object hashes.
This result is for the standalone Half-square image; a combined image
requires its own native qualification.

Both dtypes run every one of their 65,536 input encodings twice: 1,024-element
batches exercise full vector blocks, and batches of at most 31 elements
exercise the scalar loop. The cases compare exact bytes, including NaN
payloads, signed zero, infinities, subnormal results, underflow, overflow,
and ties. The scalar batches check output metadata, independent Storage and
Version, unchanged input bytes, and actual release of both handles.

The full ownership matrix adds rank-zero through rank-four shapes, empty
tensors, vector/tail boundaries, 76 preserve-cast geometries per dtype,
and a 262,144-element constructor-capacity tensor. Every case checks physical
and logical result bytes, dtype, shape, strides, input immutability,
independent Storage/Version, and output survival after all input handles
are released. Every new request must be refused by the original parent with
an unchanged whole owner. Every successful operation also precedes an
invalid suffix in the same frame, requiring complete transaction rollback.

The layout matrix constructs actual reachable Half descriptors through F32
views and preserve-format conversion. Dense permutations remain strided;
gaps, overlaps, offsets and broadcast strides that the conversion
materializes are checked as the resulting Half descriptors. This standalone
projection retains its fixed parent's public Half view-construction boundary.

Each dtype independently reaches a real OS allocation refusal under a
reduced `RLIMIT_AS`. The whole owner must remain unchanged; restoring the
limit must make the identical request succeed. Same-frame square-to-square
chains compare both operations separately, including the fourth power in
the second result. Stale-token controls and final owner cleanup run on every
session. Six existing Half ReLU/negation/round cases and existing F32/F64
square cases execute on both parent and candidate and compare exactly.

## Composition

`project.py` pins the two new HIA files and 30 reused native definitions,
including the transitive numerical helper closure. The compiler and linker
are separately pinned because Half rounding is provided by those native
toolchain intrinsics. The original complete `unary` body is renamed to
`half_square_previous_unary`; a checked wrapper selects only dtype 5/6 and
operation 16. The complete inverse reconstructs all original source bytes.

The standalone source starts from fixed858 and has 861 functions. The
callable `apply_extension(parent)` accepts a combined source with identical
pinned dependencies. Duplicate application, collisions, and dependency drift are rejected. The projection must preserve every
unrelated function definition. `qualify.run` accepts a
`source_admission(parent, candidate)` callback for a separately verified
combined image; the original-parent regression image remains pinned.

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_square/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/torch-env/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-square-run
```

Use a new output directory outside the source checkout. On a constrained
shared host, hold the same execution lock as other native/Torch jobs around
this entire command; the driver acquires no inner lock. This single entry
projects and cold-builds two independent images, requires all sixteen object
files and both executables to agree, then runs the full observer once.
It preserves original process output, wire frames, oracle input/output
streams, and failures. `ci.json` binds source/toolchain/build identities to
the full qualification, and [execution.json](execution.json) is its compact
committed receipt.

This is a CPU forward extension within the existing rank and resource
bounds, verified against pinned Torch 2.15.0+cpu with AVX2 and one thread.
Half differentiation, mutation variants, other backends and the complete
PyTorch declaration/subsystem contract remain work for the larger rewrite.
This extension does not grant canonical completion credit or replace the
default runtime automatically.
