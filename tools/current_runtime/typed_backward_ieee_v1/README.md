# IEEE values in typed automatic backward

This module extends the corrected 2,069-function typed automatic backward
runtime with NaN and infinity seeds and accumulation. It adds two native HIA
functions and redirects the existing seed validation and accumulation calls in
`tb220_backward` and `tb221_backward`. The resulting source has 2,071 functions.

## Composition

The parent must have SHA-256
`3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296`.
It includes the chain's ordered final-edge release repair and its first-gradient
singleton-stride preservation. Build that exact parent through the combined and
chain composers before applying this extension:

```sh
python3 -I -S -B tools/current_runtime/typed_backward_ieee_v1/compose.py \
  --parent /absolute/path/to/source2069/aggregate.hepta \
  --output /absolute/path/to/source2071
```

The output directory must not exist. It contains `aggregate.hepta` and
`source-admission.json`. Source composition checks every complete function,
native block arity and SSA names, unchanged external dependencies, and an inverse
that recovers every byte of the fixed parent. The other 2,067 parent functions
remain byte-identical. Use the normal portable partition and linker tools to
compile the resulting aggregate; the composer is not a numerical test.

## Native behavior

`seed-readable.hepta` retains the complete original seed walk, logical-address
checks and two-byte reads. Its sole value predicate accepts all 65,536 raw
Half/BFloat16 bit patterns. Descriptor validity, dtype and shape matching,
storage independence, creation Version, geometry, graph depth and ownership
checks still run in the original backward functions.

The first gradient uses the existing raw16 scatter and binding path. Repeated
backward calls add the complete scatter contribution into the existing leaf
gradient. `accumulation.hepta` uses the inherited Half/BFloat16 arithmetic
helpers, including their F32 intermediate and dtype conversion. The existing
contiguous leaf-gradient domain supplies unit inner strides; singleton axes are
handled by the inherited inner-extent helper.

For the fixed CPU arithmetic contract, full groups of 32 elements use the
vector-prefix NaN rule and remaining elements use the scalar-tail rule. Half
addition gives the right NaN priority in that prefix and the left NaN priority
in the tail. BFloat16 converts a resulting NaN to `0xffff` in the prefix and
`0x7fc0` in the tail. Opposite infinities are accepted and produce the inherited
arithmetic's NaN result. These rules are an explicitly bounded CPU contract;
this module does not claim a universal NaN payload across CPU architectures.

The original read-only accumulation preflight precedes the write pass. Version
capacity checks, the single successful Version bump, `.grad` clear/binding,
private parent/leaf retention and ordered final release remain in their original
functions. No protocol opcode is added. Opcode 220 keeps its one-edge domain;
opcode 221 keeps its bounded chain domain and `retain_graph=True` requirement.

## Regression migration

The original frozen 136-case leaf and 148-case chain corpora document the earlier
finite-seed domain. Their old NaN/infinity refusal expectations must not be
silently treated as current success criteria or rewritten in place. A successor
regression should explicitly map these zero-based indices to successful
backward calls:

| Frozen corpus | Infinite seed | NaN seed |
| --- | --- | --- |
| 220, Half | 125 | 126 |
| 220, BFloat16 | 133 | 134 |
| 221, Half | 135 | 136 |
| 221, BFloat16 | 143 | 144 |

Each corpus's other 12 declared refusals remain unchanged. The successor should
also observe first-gradient payloads, repeated accumulation, signed zero,
signaling/quiet NaNs, opposite infinities, offset/strided seeds, counts around
32 and 64, gradient Versions and release lifetimes. Actual fixed-Torch
observations and fresh native execution are required to establish that
regression; the source-admission file deliberately marks numerical qualification
as false.
