# NG3951 audit-order source lemmas

This packet contains **conditional source proofs**, their complete inputs and
failed iterations, and 21 source controls. It does not grant the original
33-stage source admission, original35 qualification, numerical qualification,
or a new native image qualification. No HIA runtime function, native image,
original numerical assertion, population, or original GuardVM budget is changed.

The original GuardVM remains at 4,096 steps and depth 128. The separate typed
SSA projections declare their own limits in the proofs and source. Those limits
are not substitutions for the original source gate.

## Source identities

| Input | Complete bytes | SHA-256 |
| --- | ---: | --- |
| Actual NG projected runtime | 11,882,484 | `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` |
| Previous projected runtime | 11,423,800 | `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2` |
| Canonical runtime | 2,664,217 | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |

All 110 registered input identities across eight retained execution reports are
included. `container.json` indexes 399 complete original members, totaling
29,224,268 logical bytes, stored as 268 distinct contents. The single CRC64 XZ
container is 2,757,352 bytes with SHA-256
`3057c08c1f0fb96dfed05cf73331ec040ae8f3719c4f06cd9606a75aec981c01`.
The base64 pieces transport those complete bytes; they are not report excerpts.

## What the proof establishes

The actual successor moves the view-audit phase after the saved-edge phase,
conditional on the saved-edge phase succeeding. Both phases increment descriptor
field 616. Cleanup compares fields 600 and 616, then clears field 616. The proof
therefore checks the actual complete phase bodies and error continuations; merely
substituting old bodies would not justify this reorder.

The successful audit process produces six complete proof documents:

1. **Private lookup.** Four complete private-lookup roots are checked against
   their complete canonical alias inverse. The result domains of four returning
   read-only validators are partitioned into zero, one, and every other unsigned
   64-bit value. Across both canonical validity outcomes and all four roots,
   the 648 partitions preserve the old pointer or zero result. This does not
   assume those validators return a particular Boolean value.
2. **Phase effects.** Eight complete typed SSA projections track the saved-edge
   phase, view phase, their base-selection functions, and the actual F64
   exclusion functions on the original dtype domain. The three counter-write
   sites increment only field 616. Branch decisions and addresses are independent
   of that field, subject to the explicitly listed memory-role contracts.
3. **Version chain.** Whole path projections connect successful base selection,
   canonical private lookup, tensor-owner validation, and version-owner lookup.
   The exact remaining descriptor-to-owner relation is stated below. The actual
   family-3 version row requires a **nonzero** field at offset 24.
4. **Current predicates.** Complete current scan postconditions and both full
   NONSCAN intervals are retained. The 24 current partitions are related to
   the 12 original partitions under the original dtype/requires-grad domains
   and the separately stated population premise.
5. **Whole transition.** The complete previous audit and predicate checker is
   executed on its exact previous source. The three changed functions have
   complete old/new inverses, and unchanged continuations and helper bodies are
   checked in full against the actual source.
6. **Order composition.** Whole-block source equations cover the actual loops,
   increments, cleanup, guards, and error continuations. The counter argument
   uses arbitrary finite descriptor vectors over unsigned 64-bit arithmetic,
   rather than enumerating a finite set of live owner states. Fourteen
   status/mismatch cases retain independent failure comparisons. The original
   object-command error normalizer is included because raw intermediate error
   headers alone need not agree.

The final status is `PASS_CONDITIONAL_AUDIT_SUCCESSOR_LEMMAS`. Each proof keeps
`native_executed=false` and `source33_qualified=false`. The complete uncompressed
proof sizes and SHA-256 values are in `evidence/current-summary.json`.

## Conditions that remain open

The packet does not establish the following whole-program prerequisites:

- Every accepted descriptor belongs to the original population and has the
  required rank, dtype, requires-grad and NONSCAN properties. The original clean
  error-header condition used by the command-domain predicate proof remains a
  condition; corrupt arbitrary headers are not silently admitted.
- All reached native loads and checked arithmetic terminate without a trap;
  accepted descriptor, Saved, counter, header and owner-table regions obey the
  stated bounds and do not alias in a way that changes their roles.
- Canonical lookup with identical arguments has the same result while the phases
  run, and ordinary owner fields are stable under counter/error-word writes.
- A descriptor accepted by canonical private lookup has the same version handle
  at offset 224 as family-1 row offset 24, where descriptor offset 192 selects
  that row. The companion storage relation is descriptor offset 216 equal to
  family-1 row offset 16. Successful view-base selection supplies the matching
  view/base fields, but does not itself prove the descriptor-to-row relation.
- The above owner and version relations remain valid throughout the reached
  paths. Generic slot deletion, release, descriptor initialization, copying and
  all potentially aliasing writes must be handled by the separate global
  invariant proof.

The earlier history audit and saved-edge phase do not directly discharge this
version relation. The later `so_audit_records` check cannot be used as an earlier
successful guard. The local version proof states this boundary explicitly and
does not claim whole-program owner coherence.

## Controls and retained attempts

The final controls retain complete original and mutated HIA bodies, each result,
execution record and traceback. The 21 controls cover wrong private results and
owner fields, a write in a read-only validator, incorrect version links or live
reference tests, incorrect dtype admission, counter addresses/increments and
counter-dependent decisions, cleanup, phase ordering, error normalization,
narrow unsigned arithmetic and floating arithmetic boundaries. They all produce
the expected source rejection.

`source-v3` is the successful proof source. `source-v4` changes only the controls:
one expected error label is corrected to match the earlier grammar rejection,
and the mutating-validator candidate is independently type-checked. The proof
modules themselves are byte-identical across those two directories.

The first two phase attempts failed for missing abstract contracts, and the
first controls attempt returned 20 expected rejections plus one unexpected
error-label classification. Their complete files remain in the original-member
archive. They are not relabeled as successful attempts.

The earlier pre-reset command diagnostic, session 77006, is known to have exited
1 with 5,491 stdout bytes and 523 stderr bytes. Its full old streams and old
source pin were lost on executor reset and remain an explicit gap. The new
post-reset component diagnostic is separately preserved and failed at the
complete audit-block inventory. The first standalone private proof lacks
separate saved stdout/stderr files; its tool terminal is retained, and the later
combined audit process has complete captured streams. These gaps do not become
invented historical originals.

## Restore and reproduce

Run with Python 3 from an otherwise empty output location:

```sh
python -I -B tools/current_runtime/successor_admission/audit_order_ng3951_v1/verify.py --output /absolute/new/output --replay
```

The reader verifies each encoded and decoded part, the complete container and
index, one complete CRC64 XZ stream, every original member's complete bytes and
mode, all registered input identities, and the public source copies. It then
launches two fresh source-only processes using the restored unchanged drivers.
All six complete uncompressed proofs and the complete 21-control report must
match the retained successful originals byte for byte. Requests, streams,
terminal records, timings and fresh reports remain in the new output directory.

Omit `--replay` for complete restoration and custody verification only. The
reader does not launch the native tensor runtime, replay an uncertain old job,
alter original source-gate budgets, or produce a final33 admission certificate.
