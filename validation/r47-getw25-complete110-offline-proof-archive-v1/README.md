# Complete getw25 source and proof byte archive

This package preserves 191 complete physical input/output records (57,126,961 bytes), the full current 82 source files and 28 clients, the complete literal 110-file parent inverse, all original ABI/DAG and SSA/CFG proof bytes, and the complete 64-unit machine metadata measured after the independent getw25 cold build.

Run the default offline reader from any checkout:

```sh
python3 -I -S -B VERIFY.py
```

The reader uses only INDEX.json and the seven parts in this directory. Historical absolute paths are archive lookup keys; the reader does not open them. It enforces a 180-second alarm and 2 GiB address-space limit. To write the current110 source files to a fresh directory, use `--materialize /absolute/fresh-directory`. The original index remains byte exact; EXPLICIT_PATH_MAP.json records the new physical locations.

The reader recomputes complete original64 envelope, ABI and DAG checks using the frozen 18,797-byte builder, verifies all27 changed files and83 unchanged files, checks complete typed forwarding and the explicit model inline projection, and reads the complete recorded SSA/declaration/CFG proofs and existing machine records. It does not execute semantic models, the compiler, linker, or native image. This archive does not supply a full SOURCE qualification for getw25.

The current source index is 37,677 bytes / f774b5acfd11bdeacd0eb37eca6d37406defb42797ec3ed778b4d1d5faff0d1d. Its literal parent is ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243. The existing independent original65 build produced image c48386e15835fbb9121f2782ccbb3c2a6a044df16c1c50e91fd4e4f834ac9bd9, 16,736,256 bytes. The archive contains complete 64-unit stack metadata and25 complete wrapper-code hex strings; ELF objects, the full native image and link payload are referenced by their original pins and are outside this package.

Five original zlib streams are represented by their exact decoded UTF-8 bytes. The producer and default reader both require zlib level9 recompression to reproduce every original compressed byte and SHA256. No JSON normalization substitutes for raw bytes. A runtime that produces a different zlib stream fails this strict check. The outer XZ has4,878,500 bytes and decodes to127,216,057 bytes; both complete hashes are fixed in INDEX.json.

Archive V1 failed because30 ledger locators were relative. The original failure, controls and streams remain in records/archive-v1 and records/actual-archive-v1. V2 changes only these30 locators and the fresh output/launch paths, with complete old/new control bytes in controls/ARCHIVE_V1_V2_INVERSE.json. All191 original identities, the producer, reader and limits remain unchanged.

V2 archive production actually completed in30.033307169 seconds. The default offline reader actually completed in9.215256792 seconds. Both exited0 with complete stdout and empty stderr, under the original180-second/2-GiB POSIX controller; no cgroup claim is made. Original JSON and process records are retained verbatim. The104 bounded transport fragments were only a transfer mechanism: the seven published parts were reconstructed and checked against their original whole-file hashes and the complete compressed archive hash.
