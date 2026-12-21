# Same-dtype complex storage views

This independent successor adds ordinary C64/C128 no-gradient transpose,
permute and as_strided views to the vector-neg baseline. It changes four
complete HIA bodies and adds one bounded admissibility helper. Python bindings,
negation bodies, the cross-dtype view guard, and real autograd paths are unchanged.

## Exact identities

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Baseline complete runtime | 12,075,412 | 8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7 |
| Candidate complete runtime | 12,086,761 | d979cf65fbb2d7fd0256beb864b3b3160f8d0c39ea71f86649ee126394c78ec7 |
| Candidate manifest | 6,044 | 49c33932ae611207ad1a8b473e67ff1750d07769beb4ae9393bddccbb4557ca7 |
| Actual fresh native ELF | 14,012,416 | 879d5643331256fc8d261455239616a7a29b7d5faf3ec803a5db3d0197d03258 |
| Actual original-format build receipt | 49,863 | 2b6419c7c7edefa2ae8e96acac448a4885dadbd2300db059f9591406d133552a |

There are 3,781 runtime functions: 3,776 old functions remain byte identical,
four old functions change, and one helper is new. All 31 source units are
reconstructed with complete whole-unit, whole-runtime and manifest inverses.
There are 31,844 external calls within the original 32,768 limit. All original
14 source/object/link/stack limits remain unchanged. A fresh 31-object build
and link completed with 32 actual tools, complete EOF and empty stderr. The
37 core builder inputs and the two outer controller/launcher inputs have
complete before/after physical and byte records.

## What changes

The complex refusal guard permits only opcodes 111 and 159 after the new
helper validates an already resolved live no-gradient C64/C128 descriptor.
The helper preserves inline rank 0..4 bounds, full geometry, storage and
version slot relationships, offset alignment, descriptor liveness and the
original same-dtype root/view relationship. A view's semantic root must also
remain no-gradient. It does not widen the shared real/index-selection guard.
`rankn_descriptor_valid` and `rankn_views_admit` use this selected path and
retain their complete old fallbacks. `to_strided_view` uses the existing
width-aware constructor and empty-aware wrapper for the selected complex dtype.

Original `to_view_base_node`, `to_view_root_retain`, base release, dtype equality,
private ownership and version-liveness bodies remain unchanged. Existing
same-frame result references continue through the original resolver. Other
complex operations still follow their original guards. No complex AD,
cross-dtype real/imag view, or new in-place write API is introduced.

## Actual observations and retained failures

The original fixed Torch comparison is unchanged: all 64 numerical cases,
12 refusal controls and two real AD controls pass, consuming all 2,240 native
frames. The complete prior result with 18 rejected view constructions remains
in the archive. No Torch capture was repeated. The strict reader compares
shape, dtype, strides, storage bytes/offset, version, gradient flags and all
IEEE words, including signed zeros and NaN payload/sign. Its 2,532 comparisons
cover 6,376 complex components.

Fourteen separately frozen finite lifecycle cases pass 716 checks in 510
native frames. They cover root-first release, creation from a surviving
nested alias, overlap, zero strides, scalar aliases, empty backing storage,
empty aliases at the end of nonempty storage and an atomic same-frame
111 -> 159 -> release sequence. The old requires-grad, reshape, unsqueeze,
old unary and SGD refusals, plus invalid-axis/range rejection, preserve both
root and alias observations and permit subsequent audit/release/use. A second
process replays every stored request against the unchanged encoder/parser
without starting a native process; its observations match byte for byte.
Successful complex in-place writes remain outside this evidence because no
such public operation was added.

The first full cold attempt failed at unit04: two new entry blocks had formal
names inconsistent with their function headers. All failed output and the six
whole-function compiler observations are retained. Only those two header
bindings were corrected; all body fallbacks remained intact. The first
lifecycle launcher stopped at input capture because it compared atime along
with stable physical fields. It started no native session. The separate
successor excludes read-updated atime while preserving full bytes and all
seven stable physical identity fields; its old source and failure remain.

## Portable reproduction

All complete task files, original failures, 31 objects, ELF, link request,
32 tool streams, source inputs, fixtures, exact fixed Torch report/producer
inputs, native traffic and terminal records are inside the lossless archive.
Content deduplication does not omit file mappings or modes. Restoration creates
and records new physical identities; it does not assert the historical inode
or timestamps have been restored.

Run from this directory using an isolated Python interpreter:

```bash
python3 -I -S -B verify.py --restore /absolute/new/output --replay
```

This restores all originals, checks their complete bytes and modes, re-reads
all cold outputs, runs the original 31-object stack inspector, reconstructs
the full linker input, rebuilds all 33 source/manifest products, and executes
the fixed64 and lifecycle offline readers. It starts no native or Torch task.
The output directory must not already exist.

To additionally rebuild all objects and ELF with the archived exact compiler
and linker, and then run the two frozen native populations:

```bash
python3 -I -S -B verify.py --restore /absolute/new/output --replay --cold --native
```

This optional command uses new output directories, original 120-second tool
limits, the unchanged direct builder and all original resource limits. It
compares every rebuilt object and the entire ELF with the archived products.
The fixed Torch reference is read, never executed or installed.

This packet grants no source33, original35, default-runtime or full-rewrite
qualification. It records the stated source delta and finite native results.
