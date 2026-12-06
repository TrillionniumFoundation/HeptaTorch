# Native strided F32 square and view gradients

This opt-in image extends wire operation 16, F32 square, to the admitted
nonnegative-stride views of rank zero through four. It preserves native graph
operation 51 and the saved input/version checks used by its first derivative.

## Implementation

The forward HIA kernel reads the input through stride-aware `tget`, assigns
the dense output's dimension order with `integer_pointwise_layout`, and
writes through `taddr`. Input and output have independent storage and version
ownership. The backward kernel keeps the existing ordered finite expression
`incoming * (2 * input)` and its leaf accumulation path.

The previous scalar NaN rule chose the input NaN whenever both operands were
NaNs. A mixed rank-three layout exposed a different result in the independent
reference's vector tail. The new HIA gradient helper derives the actual
multiplication iteration order and chooses the matching operand at each
logical position. The first failed comparison is retained with the successful
qualification evidence.

`project.py` starts from the fixed 858-function parent, composes the existing
strided unary implementation, and replaces exactly two pinned square bodies.
It checks a complete inverse of both replacements, pins unchanged native
dependencies, and adds the shared gradient layout functions. The callable
`apply_extension` also accepts a separately composed image with the same
pinned predecessor bodies.

## Executable qualification

`qualify.py` compares 194 native cases against the locked CPU Torch oracle:
97 geometries with and without gradients. They include transpose, offset,
gapped, overlapping, broadcast, degenerate, empty, and rank-four layouts.
Comparisons require exact physical output bytes, logical output bytes,
shape, stride, leaf-gradient bytes, unchanged input storage/version, and
independent result ownership. Inputs and incoming gradients include signed
zeros, subnormals, infinities, and signed signaling and quiet NaNs.

Every case also executes the original parent. Its 176 out-of-scope refusals
must preserve the exact owner state; its 18 existing successes must continue
to match the reference. Additional controls exercise failed transactions,
saved-input mutation through a view, releasing input view handles, repeated
backward accumulation, and final owner reclamation.

`seed_layouts.py` exercises 28 cases and 84 backward rounds with noncontiguous
gradient seeds, including vector tails, transposes, gaps, zero strides, and
rank-four layouts. It compares leaf and retained nonleaf gradient bytes and
metadata, releases seed base handles before backward, clears gradients, and
releases the graph after the final round. Each expected byte string is saved
in a length-prefixed stream with offsets and hashes.

`ci.py` builds the original predecessor and two independent candidates,
requires identical candidate source, all 16 native objects, and ELF, then
runs both observers. It checks the complete source admission and the pinned
reference's 11 provenance conditions. A successful report describes only
the executed matrix; it does not promote the canonical compatibility count.

```bash
python3 -I -S -B tools/current_runtime/opt_in_square_strided/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/outside/the/checkout/square
```

An optional `--oracle-lock /absolute/path/to/shared.lock` serializes oracle
processes on constrained hosts while permitting independent native builds.

The admitted scope remains first-order F32 CPU square for the specified
layouts and exact AVX2 oracle. Higher derivatives, negative strides, other
dtypes, devices, and the full PyTorch surface are not qualified here.
