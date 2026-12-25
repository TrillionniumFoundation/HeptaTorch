# Shrink: reuse an existing wrap delta

This package contains one finite source optimization in the existing ordinary F32 forward helper
capacity_f32_elu_celu_gelu_forward_r46_v1. Its unchanged callers and guards restrict the accepted
execution scope to the previously established ordinary F32 paths with rank at most four.

The only incoming edge to cap_shrink_math now passes the wrap subtraction already calculated
in cap_element. The receiving block gains its fourteenth parameter and drops a constant and
a duplicate int.sub.wrap instruction. The original sixteen-parameter limit remains unchanged.
The proof treats all u64 values and opaque results as arbitrary; it assumes neither fixed kind
values nor stable repeated reads. All 21 call instructions, the five relevant ordered opaque
events, all branch conditions, and the other 17 complete blocks remain unchanged.

## Run the declared local check

Use a fresh output directory outside this package:

~~~sh
python3 -I -B -S replay_local_static.py --output /tmp/shrink-delta-local-check
~~~

The command verifies the complete package inventory and file pins, replays the original
transform and finite symbolic verifier, reproduces the original effect JSON byte for byte,
and checks all three edits in both directions. It reconstructs the complete owner16 unit
in both directions, checks its original signatures, imports, exports, call sets and fourteen
limits, and binds the fourteen supplied current scope bodies and their accepted guard records.
The original measurement-controller adaptations and all eleven unchanged utilities are also
checked. Only the pure syntax functions are extracted from reference/build.py; its program
entry and native build routines are not executed.

This local command does not restore or admit a complete runtime, replay the historical 82/14
ancestor gates, compile objects, link an image, run native applications or Torch, or qualify
behavior. It does not replace any complete source, cold-build, or behavioral gate.

## Measured objects already on record

The original two-object measurement compiled the complete before and after owner16 units
using the same fixed compiler and original limits. Both compiler processes exited zero
with empty stderr. The publication producer independently read both whole original ELF
objects, their source inputs, original terminal records, and complete streams. It parsed the
ELF section and symbol tables without invoking the compiler again.

| Quantity | Before | After | Change |
| --- | ---: | ---: | ---: |
| Owner16 source bytes | 339,721 | 339,648 | -73 |
| Owner16 HIA instructions | 4,097 | 4,095 | -2 |
| Owner16 executable-section bytes | 362,515 | 362,491 | -24 |
| Complete object file bytes | 458,496 | 458,472 | -24 |
| Target machine-code symbol bytes | 9,639 | 9,615 | -24 |
| Relocation entries | 432 | 432 | 0 |

Before object SHA-256: f21cfaa127a773b6e56fd43798ab16d8a6ba1d73e3d1078c2e25e90e1da5ac49
After object SHA-256: 1d2b9ed5352345a5d9c3d681f1168ab0da559a2f8926f7401a823beb2fc3876a

OBJECT_MEASUREMENTS.json records the independent ELF reading and the historical object pins.
The objects themselves remain in the original private measurement directory. A full linked
image was not measured. No image saving or behavioral score follows from this 24-byte result.
The existing common-image deficit remains 86,016 bytes (84 KiB); this change is not applied to
the running final4402 source task.

## Contents and evidence boundaries

The complete before/after target HIA, before/after owner16 units, original transform, original
finite verifier, original effect JSON, original pure-parser source and current scope HIA retain
their original bytes. The other functions in the complete unit are included solely to verify
the full-unit inverse and unchanged ABI/import/call relationships. Their semantics are not
newly expanded or qualified by this package.

The three original tasks covered here are the finite proposal, the measurement preparation,
and the actual two-object measurement. All three succeeded; there are no failures in this
finite task history. The first publication reader separately failed because its AST source slice included a terminal newline; PUBLICATION_FAILURE_HISTORY.json preserves that full failure and PUBLICATION_RUNNER_REPAIR.json preserves the exact repair. The three original tasks' six durable records and complete terminal streams are
retained, with public identity placeholders. Historical metadata still explicitly identifies
the original content pins. ORIGIN_INDEX.json separately gives the actual public byte pins.

Operator paths, machine names, original job identifiers and nonces use consistent, equal-width
public placeholders, including encoded metadata. No original launch nonce is published.
The complete original metadata and whole forward/reverse identity projections remain private.
Arithmetic values, HIA, transform code, finite proof bytes, record order and edit coordinates
are preserved. Deep ancestor source trees are represented only by their original pinned
references; they are not copied into or revalidated by this local package.
