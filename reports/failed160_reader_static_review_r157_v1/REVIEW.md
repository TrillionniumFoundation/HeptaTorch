# Independent static review of the failed native160 reader

This review found no additional confirmed semantic wiring defect in the reviewed v4 source. It does not execute or qualify v4, the original native run, a reference worker, or an observer.

## Exact source relationship

The complete v1→v2, v2→v3 and v3→v4 reader chains were checked in both directions with every replacement cardinality. All endpoint pins and embedded complete originals match the actual source files. The original 6,723-byte exact JSON codec remains an unchanged prefix. The appended iterator is derived from the whole original encoder by three declared edits; its entire 2,530-character inner `emit` is unchanged. `source-comparison.json` records these direct text checks.

The current v4 config binds the complete 4,780-byte lazy parser, 9,580-byte streaming codec and the complete original codec among its 54 inputs. The review retained the entire config and all source/inverse files, rather than excerpts.

## Parser and traversal

The helper validates the full ASCII JSON object, requires exactly one results array containing 160 complete dictionaries, retains all metadata, rejects duplicate keys and nonfinite numbers through the original decoder hooks, and requires complete EOF. Every result is decoded once to establish its exact span; each later consumption reparses the same immutable text and checks the exact endpoint. The current encoder and reader use only the provided length, truth, iteration and integer-index operations. The new number census traverses nested iterators without eagerly retaining the entire array of decoded cases.

The reader still compares every canonical pretty-layout byte plus the final newline against the complete original report. The original 40-response census, 26 chunks, 14 transport failures, gzip CRC/EOF, full report pin, source census, 160 records, exact four failure tracebacks and recorded transport totals remain required.

## Confirmed correction and qualifications

The original native binding sorts `Path` objects. The initial reconstruction sorted full strings. v3 restores `sorted(paths, key=Path)` in both census enumerations; its whole inverse retains the prior code and failure. This is a real ordering correction, not removal of a source-identity predicate.

The encoding loop flushes after its buffer reaches 65,536 bytes. A whole string token may already exceed that threshold, so this is not a hard 64 KiB fragment or allocation limit. Whole-byte comparison remains intact. The raw report and decoded ASCII text also remain resident; the review does not establish a peak-memory limit or diagnose earlier exit137 outcomes.

The lazy `Results` class covers the operations used by these consumers. This is not a general claim that all inherited list methods have ordinary list semantics.

## Original failure and scope

The original native run remains `FAIL_160_F64_ADD_SUB_CASES_RETAINED`, with 156 recorded successful cases and failures 126, 128, 132 and 134. Its aggregate zero counters are conditional failure sentinels in the original `run.py`; they are not interpreted as evidence that no backwards or mutations executed. The reader separately counts completed successful records and does not invent partial counts for failed cases.

The review ran only source-text and JSON-metadata comparisons. It did not import any reviewed module, parse the 90 MB aggregate, reopen original physical case/Owner/frame evidence, or execute native, Torch, runtime observers or H tasks. Actual v4 terminal evidence and lossless-data results belong to the owner's independent execution. All broader source, family and numeric qualifications remain separate.
