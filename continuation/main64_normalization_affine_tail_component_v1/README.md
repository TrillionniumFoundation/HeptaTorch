# Exact affine-tail composition on the BN/NLL/Gather unit

This component applies the two fixed normalization affine-tail changes from main
e0665e245d971ba0679c5ddbdf6fe70c8f0c3801 to the complete Gather-on-NLL unit
7cbf7569d62130f23e15affcfde8f0c24b811a7a. The already selected BatchNorm
dead-parameter cleanup, NLL functions and Gather functions are retained.

The result is a complete independent unit candidate. Its new aggregate,
SOURCE manifest, full-source census, physical object and linked image remain
unbound. The currently active SOURCE4397 and its workflows are unchanged.

## Exact composition

The original BatchNorm body is 0964e0f4 (6,333 bytes). The original affine-tail
body is e1266257 (5,309 bytes); the published dead-parameter body is 462ac516
(6,284 bytes). Applying either change first and then the other yields
0bf1f1d5 (5,260 bytes), with exact whole-function inverses in both directions.
That final body also exactly matches the fixed BN capsule's separate
current_static_5309 after body. No preimage is relabeled.

All seven dead-parameter literals lie entirely before the affine cut in b28.
The affine transformation retains that complete prefix. The new composer
independently reconstructs the original fixed cut, marker, pre-cut call order,
argument vector and mode suffix from the complete original functions and
checks the original whole inverse record. It copies the complete original
4,201-byte helper unchanged. It does not execute either Python transform,
the original typed/opaque engines, or any closed review entry.

The complete unit forward edits are one full exports line and two complete
function replacements, followed by the exact helper append. The reverse
removes that final helper and reverses the three complete replacements.
All 105 other full function bodies and all 112 import declarations are
byte-for-byte identical. The relative order of all 107 original exports and
all original public declarations is preserved.

| Local unit measure | Before | After |
| --- | ---: | ---: |
| Source bytes | 402,418 | 404,821 |
| Definitions | 107 | 108 |
| Imports | 112 | 112 |
| Signature slots | 219 | 220 |
| Blocks | 1,002 | 1,005 |
| Instructions, including terminators | 5,627 | 5,624 |
| Call instructions | 1,349 | 1,344 |

These are local source counts. They are not object, relocation or image
measurements, and no historical object savings are transferred.

## Scope and caller boundary

The fixed affine capsule's complete softmin caller 383632b9 is 43,175 bytes.
The actual fixed SOURCE4397 caller f8817049 is 42,479 bytes. These complete
bodies differ. The old replay's strict whole-caller identity would therefore
reject substituting the current body, and this component does not weaken or
invoke that gate.

The exact current caller is extracted from its complete 264,021-byte unit.
Its full layernorm block b84 and full batchnorm_eval block b90 are individually
byte-for-byte equal to the fixed original blocks, including their argument
setup and outgoing edges. The complete fixed 8,143-node parent graph identifies
that caller for both targets. Thirteen distinct called ABIs across the
original bodies and helper agree with the current unit declarations; each
original wrapper uses twelve distinct callees.

The new helper name is absent from the complete fixed parent graph and from
the latest full unit. This is a finite name check using the already sealed
graph. It is not a fresh all64 source, SCC, stack or physical-object admission.

## Review and publication

compose_unit.js implements the finite composition and whole inverses.
input.json contains every exact source locator.
complete-unit-derivation.json retains the complete edits, helper, seven
cleanup literals, individual function identities, caller blocks and boundaries.

The new finite author review passed 12,881 checks over 39 complete logical
roles, totaling 2,792,036 bytes; 28 unique bodies total 2,663,158 bytes.
The entry API is Function(entryRaw)()(IO,H). It compares the entire recomputed
serialized finding with component-findings.json. This entry is separate from
all closed source and capsule entries.

The selected twelve affine originals are copied without changes under
original-affine/. Their LOCK is provenance for these selected complete files;
this package does not claim to reproduce the capsule's entire inventory.
The existing BN transform, BN derivation, exact parent input/graph and
Gather-on-NLL READY/derivation remain explicit publication dependencies.

A future complete SOURCE successor must bind the full parent chain and
after unit, rebuild the aggregate and manifest, retain the NLL alpha
companion and all other source/client files, and rerun its original required
source, object-domain, stack, compiler and execution gates. The original
fourteen limits remain unchanged. No new test population, protocol, memory,
F64, high-rank or VM route is introduced. This component creates no workflow,
selection, ref update or native qualification.
