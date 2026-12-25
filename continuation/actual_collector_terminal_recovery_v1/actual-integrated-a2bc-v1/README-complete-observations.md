# Complete original observations: old integrated a2bc failures

This package reads the two already captured jobs from run 51713476124, attempt 1, head 11d3efe610c1c6584f2e31ac846cc951d878b03a. It requests no Actions logs/artifacts, executes no child process or new case, and changes no reference.

## Reproduction

Read replay-complete-observations.js by its immutable pin, then call `await Function(entryRaw)()(IO,H)`. IO.read(pin) returns complete immutable UTF-8; H.identity(raw) returns Git blob SHA, bytes, and SHA256. The entry checks its reviewer and sealed finding, recomputes the complete observation, and requires the pretty-printed JSON plus final newline to match byte for byte.

The completed replay performs 6,711 checks over 17 inputs totaling 3,495,594 bytes, excluding the entry's additional reviewer/finding reads. Inputs comprise two captures, two terminal manifests, ten parts, the original decoder, an exact alias of the existing integer-preserving JSON codec, and the complete original lifecycle cases.py. No blob larger than 1 MiB was fetched directly.

## Original retained evidence

| Job | Whole UTF-8 | Whole binary | INDEX_ONLY | MISSING |
| --- | ---: | ---: | ---: | ---: |
| public-heaviside-profile / 159862915832 | 56 | 0 | 3 | 213 |
| f64-leaf-version / 159862916392 | 169 | 0 | 54 | 117 |

All 225 whole text bodies are identity-checked. Complete JSON, recovery JSON sequences, and complete JSON lines in preparation stdout are parsed. Unsafe integer tokens remain exact decimal lexemes: Heaviside 6 packet + 382 body tokens; F64 108 packet + 32 body tokens. INDEX_ONLY stat integers are not taken from rounded JavaScript Number values.

All 27 whole original supervisor receipts have matching complete streams, terminal exits, EOF flags, and original exact-incarnation cleanup evidence. This reads recorded stop proofs, without querying historical process tables.

Two complete Heaviside cold build reports retain 53 module records and 54 compiler/link process records each. They report old a2bc source, 4,230 core functions, 43,460 blocks, 199,784 instructions, and the original 14 limits. Both declare the same native binary: 16,236,544 bytes; SHA256 ee620023096739a987dc35333662030c0e15dd2a6c6e36e5de88400f57a85f31. The F64 build reports remain INDEX_ONLY; its own complete stdout and stop receipts independently declare the same source/binary without substituting the other job's reports.

## Heaviside observation

SOURCE, two cold builds, profile read, and installation complete. The following standard-library three-case smoke used -I -B, without -S. Its installed loader re-entered the unchanged SOURCE reader, which required actual CPython3.12 -I -S -B. The whole traceback records that ValueError before any native smoke case. Torch52 preparation/reference and public Heaviside52 never began.

This reader's author also authored the later one-literal smoke-caller fix. These old observations neither execute nor qualify that fix and do not establish arbitrary site-enabled public-loader support.

## F64 observation

The original wheel reference completed all 28 cases and 46 backward attempts. Its actual build is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; the recorded 31a source-semantics label is not a successful exact31a CPU build receipt.

Both native images retain two original before-client None refusals and fail after at ordinal14, float64/implicit-default, scalar square. The complete comparable objects differ only at $.steps[0].gradients.x.version: native0 versus reference1. Both gradient payloads contain all F64 bytes for4.0; the original strict assertion remains unchanged.

There are 16 whole positive comparison objects and 23 whole successful native case carriers. The reader uses the exact four-field projection from the complete original cases.py to compare available values, layouts, versions, and lifecycle fields, retaining original error text separately. It checks 296 existing metadata snapshot occurrences. Available cleanup carriers record eight zero tables. Four complete native transport reports record clean stops, but frame binaries and raw Owner payloads are absent here and are not reconstructed. Native case27 was not reached.

## Qualification boundary

Both original jobs failed. There is no full old-a2bc regression pass, Heaviside52 pass, F6428/46 pass, newer86c827/273f qualification, exactCPU31a qualification, or whole-PyTorch qualification. INDEX_ONLY and MISSING remain unavailable. Identities declared inside complete reports are distinguished from complete payloads emitted in the terminals.
