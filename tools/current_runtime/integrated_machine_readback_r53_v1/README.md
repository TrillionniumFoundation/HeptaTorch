# Complete R53 object, linked-byte and stack readback

This reader binds the complete 110-file source, actual fresh 64+1 build, every
compiler object and exact native ELF before doing an independent link and stack
calculation. It does not run the tensor runtime or rebuild the toolchain.

| Actual image | Object count | Stack nodes / edges | Relocations | Required stack |
| --- | ---: | ---: | ---: | ---: |
| Typed-owner `0ab903cf…` | 64 | 8,302 / 28,121 | 25,105 | 465,616 bytes |
| Combined Parameter/high-complex `b7c2cf46…` | 64 | 8,330 / 28,110 | 26,478 | 469,536 bytes |

Both complete ELF files match byte for byte. The final image is 16,764,928 bytes,
leaving 12,288 bytes below the unchanged 16-MiB limit. Its longest stack path is
465,440 bytes; the original 4,096-byte reserve gives the required stack above.
The final guarded readback completes in 6.448528 seconds under a 600-second deadline
and an inherited 4-GiB POSIX address-space limit, with exit zero, both pipe EOFs
and empty stderr. This is not a claim about cgroup enforcement.

## Independent calculations

The complete original stack reader checks each machine prologue, declared
frame size and source-derived call row against the object stack matrix. A
separate depth-first postorder then computes every function's stack path.
Every result equals the original queue-based algorithm, and all four original
cold-build stack aggregates agree. The complete graph and all per-function
paths are retained; agreement is not limited to the maximum.

The new entry also rejects direct self-calls explicitly. The inherited original
stack-table reader excludes such edges under its tail-call convention; this
wrapper requires a separate verified rule before accepting a future recursive
source. All 64 current sources have zero direct self-calls. The independent
review also directly reconstructed all source edges and checked every physical
function interval and source/symbol row.

The ELF reader parses every symbol, section and relocation in original linker
request order. It reproduces the original alignment, resolves every external
symbol and independently computes every signed PLT32 displacement. Relocation
writes must be disjoint and remain within their sections.

The complete 4,096-byte startup prefix is computed from the exact pinned
image16 linker's complete `f6` function. All 191 writes and five workspace reads
execute in a bounded model of its verified little-endian helpers `f13`, `f14`
and `f15`. This includes the full ELF/program headers, runtime startup bytes,
`step` and `close` call displacements and the actual stack requirement. It does
not copy a prefix from another image. The reader then compares every header,
text, relocation, alignment and final padding byte with the actual ELF.

`original/image16-linker.hepta` has SHA-256 `cf0678cd…`; the published content
lock binds it to native linker `63ccc847…`. The reader uses that existing
source/native lock, without claiming an additional independent compiler or
linker bootstrap. Source semantics, numerical populations and complete PyTorch
contracts retain their separate gates.

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/integrated_machine_readback_r53_v1/run.py \
  --candidate /absolute/source/candidate \
  --composition-index /absolute/source/SOURCE_INDEX.json \
  --source-index-sha256 EXACT_SOURCE_INDEX_SHA256 \
  --binary /absolute/cold/native/heptatorch \
  --expected-sha256 EXACT_NATIVE_IMAGE_SHA256 \
  --build-report /absolute/cold/native/build.json \
  --output /absolute/fresh-machine-readback
```

`COMPLETE_READBACK.json.gz` retains all decoded objects, source/machine stack
tables, graph edges, per-function paths, globals, relocations, prefix writes and
input identities. `SUMMARY.json` binds the exact compressed and uncompressed
records. The final complete record is 15,856,892 decoded bytes, compressed to
1,131,332 bytes. The original successful process and pipe records are retained,
including the preceding complete readback before the explicit self-call guard.

The first controller attempt rejected a schema mismatch: the cold receipt has
four stack aggregates while the full recomputation also contains every
per-function path. Its original reader and observed tool failure remain in
`evidence/attempt1`; separate raw stdout/stderr files were not retained for that
attempt. The corrected reader compares all per-function results with the full
original algorithm and the exact four aggregates with the actual cold receipt.
Both actual successful complete readbacks use the corrected pinned reader.
