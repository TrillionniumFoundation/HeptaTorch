# Existing closure where route on common clone1888

This directory qualifies one existing closure route on the fixed corrected
clone1888 image. It adds no HIA production function and changes no frozen
production file.

The actual native run and complete physical replay passed on 2026-12-14 UTC.
The original reference was captured earlier by actual fixed official Torch;
it is rebound and checked here, not claimed to be a new Torch execution.
The full PyTorch rewrite and all thirteen imported closure routes are not
qualified by this finite result.

## Actual result

| Item | Observed result |
| --- | ---: |
| Original immutable reference rows | 48 |
| Actual native matrix cases | 47 |
| Successful numerical cases | 45 |
| Matching original operator broadcast refusals | 2 |
| Reference-only constructor overflow | Case 40 |
| Independent protocol transactions | 83 |
| Protocol refusals / acceptances | 82 / 1 |
| Late transactional failures included above | 8 |
| Native child processes | 48 |
| Complete 17-field snapshot comparisons | 1,953 |
| Original reference snapshots | 1,587 |
| Actual request/response frames | 1,516 |
| Complete Owner observations | 4,309 |
| Unique complete Owner objects within children | 883 |
| Full-Owner rollback bytes compared | 58,718,016 |
| Full-Owner read-only bytes compared | 417,317,328 |

The native process completed with exit 0, no stderr and both supervisor stream
EOFs. Its elapsed time was 13.724269 seconds and maximum observed child RSS
was 68,820 KiB. The complete replay completed in 10.933421 seconds with exit 0,
no stderr and maximum observed child RSS of 71,288 KiB. These are observations
from this execution, not general performance claims.

The successful cases include 43 same-dtype outputs and the two original mixed
promotion outputs, F32/F64 to F64 and I64/F32 to F32. There are 12 non-C output
layouts, 3 empty outputs, and 9 raw Bool cases. All original physical Bool
bytes are preserved according to the where reference; clone's distinct Bool
normalization rule is not reused as a where oracle.

Case 40 failed during upstream construction before any input Tensor existed.
It remains present, ordered, and explicitly reference-only. This suite does
not count it as an executed native success or refusal. General scalar
conversion, all promotion pairs, autograd, AD views and the other twelve
imported closure routes are outside this result.

## Complete original sources and reference

The historical source commit is
`a344a305da3480344ab3e10adb5d436da65cc476`. Whole original files are retained
under `vendor/where48`, with their original paths, byte lengths, SHA-256 and
Git blob SHA-1 identities in `frozen.json`.

The original observation stream is retained in `reference/observations.jsonl`:
918,723 bytes, SHA-256
`948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4`.
The physical original report is 51,484 bytes, SHA-256
`5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445`.
Its exact bytes were restored from the complete original H stdout and checked
against that pre-existing whole-file identity.

The original `reference_binding.py.verify_captured` runs unchanged over the
complete eight local and seven external byte inputs. It checks the original
positive launch and terminal records, all three original stdout/stderr pages,
the complete physical report, unchanged fixed recipes, all 1,587 snapshots,
and all 32 original record mutation refusals. This verifies retained historical
execution evidence. It does not claim that the historical filesystem was
accessed again or that Torch was rerun.

The fixed cases module performs its original reversible geometry projection,
with the full 48-row denominator, original record line hashes and complete
expected snapshot values unchanged. Its positive snapshot checker also runs.

## Explicit new source and wire admission

The candidate is the corrected clone1888 image:

- Source SHA-256:
  `2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a`.
- Native ELF SHA-256:
  `d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d`.
- Production profile SHA-256:
  `8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2`.
- 1,888 functions and 35 compiled units.
- New qualification profile:
  `clone1888-closure-where48-v1`,
  SHA-256 `a85544d368c8a617e0679c604fe0d5d8111691d8c14dd9dff04f7ee7d5b73369`.

The fixed production reader executes all original complete-build predicates
and proves the complete inverse to common1877. The historical 1409 or 1487
build receipt is not accepted as this image's admission.

The only derived line in the original semantic gate replaces its historical
absolute 1409 source-admission call with the explicitly bound current arena
proof. Replacing that line back reconstructs the entire original gate byte
for byte. All numerical, 17-field, noAD, physical Owner, alias, Version,
mutation-proxy, release, refusal and late-rollback predicates remain intact.

Of the original 44 transitive arena functions, 41 remain byte-identical.
The three explicitly changed validators are `rankn_descriptor_valid`,
`rankn_geometry_count` and `rankn_geometry_hold_valid`. Their old and new
whole hashes are separately listed. The complete current arena closure of
55 functions is independently enumerated and bound. The original
`arena.inspect` executes unchanged, including the descriptor-page
Storage/hold bijection, all live ownership tables and final reclamation.

The composition's old 152–164 to new 190–202 mapping is declared in the new
profile. This suite actually exercises only old 162 to new 200. The bridge
changes only the first word of each command record. Every packet checks that
all other bytes, payloads, alignment and operand words remain identical.
Actual retained frames contain the current opcodes. Response decoding refuses
old closure opcodes and reverses the declared new response opcode for the
original semantic checker.

The pure bridge controls cover 21 command records, payload bytes containing
opcode-like words, 17 malformed response refusals and unchanged statuses
1, 2, 5 and 7. They are protocol translation checks, not native qualification
of thirteen routes.

## Run

Use the complete retained cold build. No reduced-population option is offered.

```sh
python3 -I -S -B tests/rankn_closure_common_v1/where.py \
  --binary /absolute/cold-build/native/heptatorch \
  --build-report /absolute/cold-build/native/build.json \
  --output /absolute/new-where-execution
```

The bundled exact reference is the default. An optional `--reference` directory
must contain both complete files with the same fixed identities.

Replay checks the current full build and exact retained producer sources,
the complete record census, every original frame and every complete
decompressed Owner. It then reruns the original case and protocol predicates
and compares the entire regenerated records and counters:

```sh
python3 -I -S -B tests/rankn_closure_common_v1/replay.py \
  --execution /absolute/new-where-execution \
  --build-report /absolute/cold-build/native/build.json \
  --output /absolute/new-where-replay.json

python3 -I -S -B tests/rankn_closure_common_v1/controls.py \
  --output /absolute/new-wire-controls.json
```

Replay starts neither native processes nor Torch. It shares the original
semantic checker with the native controller and is not advertised as a second
independent numerical oracle.

The historical controller's untouched report schema still mentions where1487.
That complete output is retained as `original-predicate-report.json`.
The outer `report.json` explicitly names this clone1888 profile, current
image, migrated route and finite limitations. The source proof records the
single reversible admission-line derivation and the complete current reader
binding, so the old schema label cannot silently transfer historical credit.

## Evidence

The compact reports in `reports` are copies of actual reports. Full framed
streams, complete gzip Owner objects, original/reference bindings, unchanged
input ledgers, producer source copies, controller logs and successful process
receipts are retained in the separately indexed evidence archive. The archive
also contains the actual execution image/build receipt/source and references
the independently archived complete two cold builds. Every archive member is
listed with its original path, mode, byte length and SHA-256 and is checked
again from the compressed archive.

