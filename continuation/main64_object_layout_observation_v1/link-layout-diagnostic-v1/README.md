# Fixed 4396 object-layout diagnostic

This is a source-only mapping and an offline reader for the observation produced by the fixed builder `05c905dc494c80cd29ef143ac721addff902dcb0`. It does not modify that builder, any original limit, the compiler, the linker, the workload, or the workflow. No actual layout report, ELF object, or new linked image was read while preparing this component.

## What the available source establishes

The complete original builder and observing builder differ only by the observer helper insertion and one call after each original object inspection. The full two-edit inverse reproduces the original builder. All thirteen original non-main definitions, including nested `main.run`, `main.bind`, and `main.save`, remain byte-identical.

The exact linker is identified by SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`, with a declared binary size of 450,560 bytes. The inspected contract, recovery descriptor, and archive index do not provide a verified complete implementation-source locator for that binary. The 2,790,265-byte archive manifest and archive parts were not read. Consequently, this component does not identify the linker's internal rejection predicates or the cause of an exit code of 2.

| Original condition | Available observation | Interpretation |
| --- | --- | --- |
| A compiler returns zero, emits no stderr, and supplies a basic x86-64 ELF header | Compiler process record and object identity | The report records this result. Separate complete streams and stopped-process evidence are still needed for an observed execution conclusion. |
| Each object is at most 1,048,576 bytes and is ELF type 1 | Unit object size and recorded ELF header | This is an original wrapper gate. The new report retains object hashes and headers; it does not contain every object payload. |
| Maximum runtime stack path is at most 8,384,512 bytes, with a 4,096-byte reserve | Original `stack` summary | This is distinct from the byte footprint of the `.hia.stack` section. |
| The link request is at most 33,554,432 bytes | All object sizes and the link process input size | The exact original formula is `36 + 8*N + sum(object_bytes)`. For 64 objects, the non-object overhead is 548 bytes. |
| The linker returns zero and emits no stderr | Link process exit, stream hashes, sizes, and EOF flags | A nonzero exit fails this wrapper condition before the image-size check. It does not disclose which internal linker condition failed. |
| A successful returned image is at most 16,777,216 bytes and has ELF type 2 | Native size when present and the original failure string | This Python postcondition runs after the zero-exit/empty-stderr and basic ELF-header checks. It cannot itself cause the native process to return exit 2. |
| No original link predicate established | Allocated-section flags, sizes, alignment values, NOBITS, metadata and stack canonical-length booleans | These are additional observations. Section-size sums are not a linked-image-size prediction. |

The conditional 16,912,384-byte figure from earlier discussion is not treated as an observed image or object result.

The original `main.run` writes `started=false` before invoking `subprocess.run`, then records `started=true` after a return or timeout. A surviving snapshot with `started=false` therefore does not prove that an operating-system process was never invoked.

## Offline reader API

`read_layout_report.js` exposes:

```javascript
const factory = Function(
  readerRaw + ";return createFixedObjectLayoutDiagnostic"
)();

const reader = factory(H, strictJsonRaw, fixedManifestRaw);
const diagnostic = reader.readReport(
  completeOriginalBuildReportRaw,
  externallyFixedReportThreeIdentity
);
```

The helper `H` supplies the existing whole-byte identity helpers. The reader verifies the exact bytes of the fixed strict JSON decoder and manifest before accepting a report. The manifest is the fixed 4396-function, 64-unit Conv-pair source tree; a later source layer cannot be substituted by changing a profile label.

The input must be one complete original UTF-8 report with externally fixed Git blob ID, byte length, and SHA-256, at most 4 MiB. An INDEX_ONLY record, a missing body, a selected excerpt, or a reserialized approximation is not a report input. Unsafe JSON integer lexemes remain explicit. Every ELF u64 is parsed from its original decimal string using BigInt.

For complete object observations, the reader independently relates the report's 64-byte header hex to the named fields, the complete section-header records to their raw header hex, the allocated-section list to its exact subset, and the metadata/stack formulas to their recorded agreement flags. It checks reported object, source, and process identities against each other and against the fixed manifest order.

False canonical agreement flags remain diagnostic data. An observer error remains an incomplete observation with its original partial fields; it is not converted into a native tool failure. Payload hashes are checked for consistency of the recorded fields, not represented as fresh reads of payload bytes.

The reader reports known wrapper failure statements only when the corresponding report fields are consistent. Its output explicitly marks missing independent origin, stop, stream, object, and linker-source evidence. It never grants native or numerical qualification.

## Future actual evidence binding

No actual report is included in this package, and `readReport` has not been invoked on a fabricated fixture. When a real capture is available, a separate caller must first establish the true workflow/job/head, exact builder and source identities, complete stopped-process evidence, and retained whole report. This reader does not fetch that evidence.

The report's optional final input map is only a reported claim. Failed builds can lack that map because the original builder writes it after successful build work. Even a matching report hash supplied by a caller is not, by itself, proof of origin.

No symbol entries, relocation entries, machine-code bodies, or complete call-graph records are reconstructed from section headers. Internal symbol limits, relocation rejection branches, image placement, alignment policy, and final image size remain unclassified.

## Reproducible source review

`replay_source.js` has the existing API `Function(entryRaw)()(IO,H)`. It reads eleven small complete inputs, verifies 169 source/interface conditions, and reproduces `source-findings.json` byte for byte. The total reviewed input size is 258,809 bytes.

This review constructs the reader factory using the real fixed manifest and parser. It does not invoke the report-reading API, Python, the compiler, the linker, or native code. It creates no test population, workflow, successful report fixture, or ref update.

The author previously reviewed observing-builder adapter/workflow interfaces and authored a related gzip-emission donor. The present deliverable is authored source analysis and a pending offline reader, not an independent audit of the unavailable linker implementation.
