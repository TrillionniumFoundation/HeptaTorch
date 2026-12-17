# Current main2817 production application after two cold builds

This is a separate application workflow for the complete current-main2817 image. It first runs the unchanged `common2817_cold_v1` source, compiler, linker, partition, ABI, object, stack, and two-cold gates. It then executes the complete application package in `tests/scoped_common2778_coexist225_v1` against the actual production ELF from cold side `a`.

The source package and its static review do not establish a native PASS. The workflow must produce its own successful current-source, cold, native, and pure-readback receipts. Earlier source, model, cold-build, standalone2492, or numerical results are not transferred to this application.

## Source and image binding

The fixed candidate is the complete 9,213,149-byte, 2,817-function source with SHA256 `fa36c63961c39fb0937fbf7036363b45348ba9da2e05624468201eb9dce74cc9`. The inherited native gate plans 54 units per side and requires 108 independently produced objects and 110 compiler/linker children across both cold builds.

The application does not predict an ELF digest. Its source preflight, native workers, pure reader, final report, and outer launcher bind the actual dynamically admitted production image at:

```text
COLD_ROOT/native-pair/a/native/heptatorch
```

The original two ELFs must have equal complete bytes and distinct inodes. The outer launcher retains both physical facts and requires the original source/cold reports and both production ELF facts to remain exactly equal before and after the application. Original cold reports retain their build-only status and are never rewritten to claim an application result.

The final application report must identify the exact physical cold root, runtime path and whole ELF identity, and the exact preflight path and whole preflight bytes. Those fields are compared with the actual outer cold admission and the actual preflight file, rather than inferred from the source model.

## Complete application population

The following numbers are required gates of the complete application, not observations supplied by this source-only delivery.

| Population | Required count |
| --- | ---: |
| Formal release native sessions | 120 |
| Formal release calls | 600 |
| Original protocol-control native sessions | 15 |
| Late-frame native session | 1 |
| Total native sessions | 136 |
| Control cleanup release calls | 78 |
| Total release calls | 678 |
| Public transport frames | 1,782 |
| Command records in all requests | 1,647 |
| Committed public success response records | 1,632 |
| Rejected frames | 14 |
| Complete Owner observations | 3,456 |

The 678 formal and cleanup release calls exclude two successful legacy protocol release probes, which remain in the complete protocol observations. Command count and public response count are different populations. In particular, the late frame contains two commands but publishes no success records. An intermediate 96-byte trial result is not a public committed response; the public rollback response is 32 bytes.

All Owner observations are consumed by the complete native/pure reader route. The source-derived size accounting is 544 observations at 305,808 bytes plus 2,912 at 699,024 bytes, totaling 2,201,917,440 cumulative logical bytes. This is a sum over repeated complete observations. It is distinct from the actual sum of per-process unique Owners, actual unique CAS blocks, and stored compressed block bytes. The latter fields are recorded from the actual evidence and are not predicted by the launcher.

The launcher reads the complete final application report and retains its whole `complete_population` object. It validates the declared scalar population gates and the complete accounting field shape without slicing the Owner records, substituting a fixture-derived report, or equating logical read bytes with disk storage. The original transport, full Owner/CAS evidence, PID incarnation, executable mapping, all source/code checks, and all original refusal/rollback predicates remain in the application package and its independent pure readback.

## Supervised execution

Run the workflow `.github/workflows/hia-common2817-native-gate.yml`. Its 14 steps preserve all 11 steps of the complete current double-cold workflow and add the receiving-source pin admission, the application stage, and the lossless application-report export. The original six archive roots remain:

```text
admission
native-pair
custody
toolchain
linker32
linker16
```

The new files are confined to the existing `native-pair` root:

```text
native-pair/application-source-preflight.json
native-pair/application-supervision/source-check/
native-pair/application-supervision/application/
native-pair/application-supervision/report.json
native-pair/application/
```

The outer launcher supervises these two exact child phases with the complete original process-tree supervisor:

```text
python3.12 -I -S -B tests/scoped_common2778_coexist225_v1/check.py \
  --cold-root COLD_ROOT \
  --output COLD_ROOT/native-pair/application-source-preflight.json

python3.12 -I -S -B tests/scoped_common2778_coexist225_v1/run.py \
  --cold-root COLD_ROOT \
  --preflight COLD_ROOT/native-pair/application-source-preflight.json \
  --output COLD_ROOT/native-pair/application
```

The source preflight has the specified 1,800-second budget. One 7,200-second budget covers the entire application coordinator, including all workers and its one independent pure reader. The workflow does not add another native or pure replay. Native-session counters are distinct from Python worker/coordinator processes and from the original compiler/linker children.

The original cold source/native phases keep their 1,800-second limits, native compiler/linker children keep their 120-second limits, original bootstrap phases keep their 600-second limits, and the job keeps its 360-minute limit. The original wire and process completion rules are unchanged. The stack path limit remains 8,384,512 bytes with the original 4,096-byte reserve under the 8,388,608-byte cap.

## Receipts and failure custody

Every original process receipt, complete stdout/stderr stream, exact argv, deadline, EOF, and process-tree cleanup predicate is retained. The outer launcher requires successful children to have both complete EOFs, no timeout, no forced cleanup, no surviving descendants, and an empty stderr stream. It also compares all fixed source inputs, including the entire current launcher, contract, source journal, and README, before and after application execution.

The outer report is written before the first child and after each completed child receipt. On an error it retains the traceback, all returned receipts, and the complete source readback attempt, then preserves the failing exit status. The subsequent custody, export, archive, member readback, and upload stages retain all available evidence. A successful upload does not change an earlier gate failure into a successful job.

The new report export calls the unchanged original `common2817_cold_v1/export.py::binary_chunks` helper. It exports every original byte of the preflight, both outer process receipts, outer report, and final application report with whole raw/compressed identities, complete zlib EOF validation, and 16-KiB base64 chunks. Missing reports are explicitly recorded; no numerical content is invented. The original complete cold reports continue to use their unchanged export step.

The archive retains every original cold input selection and all six complete output roots, then adds every current application/receiving source and the full workflow inverse. The complete original archive parser, member readback, upload retry, and final artifact-identity gate remain in force.

## Whole-source preservation and qualification scope

`source-edits.json` retains complete physical before-images and complete forward, recorded-position, and global inverses for the launcher, source contract, and README. Fourteen complete original helper definitions remain byte-identical in the launcher. The source guard verifies the full original definition census, including decorators, and the running complete source. The separate workflow ledger retains the entire current double-cold workflow and all complete original stages.

The current application gate addresses activation, actual legacy release behavior, lifecycle, ownership, protocol controls, and complete saved-data readback on the admitted current-main image. Full typed3104 numerical/backward qualification, arbitrary PyTorch behavior, and a complete public rewrite remain outside this gate. Public qualification remains `HOLD`.
