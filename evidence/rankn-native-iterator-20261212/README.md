# Exact rank-N iterator: native execution and independent replay

The unchanged HIA iterator `b51b53abef01c1f80aef472701e9ffa222b2eae40ca387a73cbaadca3bad5302`
now has actual Linux x86-64 machine-code execution of all **42,218 original
arithmetic cases**. It produced **8,307 successful offsets** and **33,911
refusals**, matching the original independent unbounded-integer reference.
Another **29 packet controls** passed. The complete 42,247-frame independent
replay checked **16,724,633 uncompressed raw request/reply bytes**.

The native image is
`26648772dd3ab9cb720cc89e70c32a415d66e5ea7188867ac351b8145af47457`;
the compiled complete nine-function source is
`b1a3119beed57a7ee6df7451c7534f60bd8aff0ea8ca59556fe6e20322c08df1`.
Six helper bodies are byte-identical to the frozen 1,317-function parent.
Both native compiler and linker exited 0, and all 83 native execution
processes exited 0 with both output streams at EOF. Every accepted packet's
complete geometry was echoed unchanged after the actual native iterator call.

## Complete original records

`actual-records.tar.xz` contains all native build source and compiler/linker
input/output streams, the complete executable, all 83 compressed request and
reply pairs, all stderr streams, every individual result row, build and
qualification reports, the original reference controller, and the actual
portable build/qualification/replay sources. `manifest.json` commits each
complete original file, its length and mode. Native tool binaries and the
whole 1,317-function parent are external pinned inputs, not duplicated here.

The first standalone harness compile succeeded but its link exited 2 because
the mandatory `close(buffer)` entry had been omitted. Its original source,
object, linker request, empty outputs and failure report are retained under
`initial-harness-link-failure/`; that failure is not counted as a native pass.
Adding the HIA close entry produced the successful build archived separately.

```sh
python3 -I -S -B evidence/rankn-native-iterator-20261212/restore.py \
  --output /tmp/rankn-iterator-originals
python3 -I -S -B tests/rankn_iterator_native/replay.py \
  --directory /tmp/rankn-iterator-originals/qualification
```

The restore command verifies archive identity and every declared regular file,
then preserves original modes in a fresh directory. The replay independently
decodes all original native frames and recomputes offsets with unbounded
suffix-product coordinates; it does not execute the native binary or import
the producer's parser.

## Scope

This is an exact arithmetic/geometry-buffer gate. It does not establish Tensor
descriptor ownership, actual Storage capacity, dtype/autograd semantics,
transaction rollback or full rank-N Tensor API support. No full PyTorch
declaration or system contract is marked closed by this evidence. The separate
Tensor integration must qualify those behaviors on its own complete image.
