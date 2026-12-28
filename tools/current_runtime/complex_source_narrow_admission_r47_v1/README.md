# Narrow low-rank C64/C128 admission after real224

This package contains two exact HIA function changes and their complete recorded source/model validation. Its fixed parent is the published real224 source index: 37,627 bytes, SHA-256 e846bf57bbf896834ded54804fa9e200c1213d0a417f1d334d3832a6a255c871, from commit 30d7560a949f211e15d1c7c13ce45affdb970544 under tools/current_runtime/real_source_low_cast_r47_v1.

## Product changes

- cast_public_to_copy_r48_v1: ten pure integer/Boolean instructions add the existing low-rank tracked C64/C128-to-C64/C128 route. Rank, requires-grad, mode and complete descriptor/graph predicates stay in place.
- native_half_cast_fill_audit_r47_v1: six pure instructions add C64/C128 to the existing low-rank kind64162 live-audit route, retaining the complete graph result check. PATCH_SPEC.json also records the separate HIGH196 four-corner commuting proof; that high-rank corner was not applied to this source endpoint.

There are no new functions, blocks, calls, imports or client edits. The aggregate runtime, its manifest and two owner units change. The other 4,453 function bodies and all 28 client files remain byte-identical to real224.

## Recorded results and limits

The new source stage completed under the original observed 180-second, 2-GiB operator limit: exit 0, 20.272949274 seconds, complete stdout 838 bytes and stderr 0 bytes. The standalone model stage also completed under 180 seconds and 2 GiB: exit 0, 8.88630684 seconds.

The recorded source endpoint is 4,455 functions, 44,693 blocks, 211,345 instructions, 25,282 external calls and 64 units. The original 14 limits, full ABI/dependency checks, all 4,455 aggregate functions and 4,483 unit instances, unique declarations, native SSA maximum slot 2,047, and the full 82-source/28-client inverse passed.

The exact dispatch model checks 29,800 synthetic states, including 32 newly admitted synthetic routes, and 10 mutations. The live-audit model checks 13,644 synthetic states, including 24 newly admitted routes, 13,620 unchanged complete traces and 8 mutations. External descriptor and graph predicates are explicit synthetic contracts; these models do not execute numerical conversion or native Owner validation.

ORIGINAL302_CASE_MAP.json preserves the original 100 source-stage failures and 202 to-stage failures. These numbers count cases, not opcodes. Exactly 38 original inputs satisfy the new narrow dispatch predicate. This is not a 38-case pass claim. The 100 tracked-view creation failures and the remaining conversion targets are outside this increment. No compiler, linker, native image, Torch or original302 case execution occurred in these stages. No historical or external targeted qualification is transferred.

## Complete code and source reproduction

SOURCE.py, SOURCE.original.py and SOURCE_CONTROL_INVERSE.json retain the original controller and the exact 19 control edits in both directions. The product's full function endpoints and exact patches are in SOURCE_SPEC.json and PATCH_SPEC.json. FIXED_INPUTS.json, MODEL_INPUTS.json and CONTROL_MANIFEST.json preserve the original control identities.

With an exact real224 assembly containing source82, client14 and canonical-client14, invoke the complete source entry as follows, substituting absolute paths:

```sh
/usr/bin/python3 -I -S -B /absolute/package/SOURCE.py \
  --base-assembly /absolute/real224/candidate \
  --base-index /absolute/package/PARENT_SOURCE_INDEX.json \
  --output /absolute/fresh-source-output
```

The entry requires the full pinned index bytes, validates every supplied parent file and writes candidate/{source82,client14,canonical-client14}, STATIC_SOURCE_INDEX.json, REPORT.json, HANDOFF.json and complete proofs. It forbids native subprocesses and network execution. Running it creates a new source execution; it does not resume the recorded execution. DECLARED_CLI.json and RUN_SOURCE_INPUTS.json preserve the exact historical operator declaration and paths. RUN_SOURCE.py is the original consumed single-use operator wrapper and is not a relocated replay command.

## Record restoration

```sh
/usr/bin/python3 -I -S -B /absolute/package/verify_records.py \
  --output /absolute/fresh-record-output
```

The reader verifies exact package membership, every complete file, the 19 control edits in both directions, all 14 base64 parts, the complete compressed/decoded archive and all nested model/SSA proof identities. It restores 36 complete original logical records from 31 content-deduplicated objects and writes RESTORED_INDEX.json and REPORT.json. Historical paths are preserved only as provenance; restoration writes under the explicit fresh output directory.

The record archive includes both actual operator handoffs, requests, launches, observed resource records, pre/post service states, receipts and complete streams; the source index/report/handoff; complete ABI/dependency and SSA/declaration proofs; and complete exact-body model records. No SOURCE controller, model, compiler, native image or Torch is invoked by the reader.

The complete original 110-file source inverse is 10,992,414 compressed bytes, SHA-256 8516b33788212e3a588c393bcd4bb52003ac2bf83020df6ad3c565024b1d6e0f, with decoded identity recorded in DETACHED_PROOFS.json. Its full bytes and all 110 embedded endpoint pairs were actually checked during package preparation. This large original is pinned on the operator host and is not embedded in the compact record archive. SOURCE.py regenerates a complete inverse from the exact published parent. The reader explicitly reports that it did not read the detached inverse in its own run.

PREPARE_PACKAGE.original.py and PREPARED_FILE_INDEX.json preserve the packaging input/transport provenance. SOURCE_CONSTRUCTION_FAILURE.original.json preserves an offline inverse-construction error that occurred before any source or model execution. The successful controller uses exact recorded offsets; the failed construction did not execute product code.
