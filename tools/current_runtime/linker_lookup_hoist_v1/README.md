# Lookup loop hoisting for the four-argument image16 linker

This is a separate source candidate for the original four-argument linker.
It changes only the complete HIA function `f8` (`global_find`).
The other 43 functions, including all object, module, stack, duplicate-symbol,
instruction, relocation, and output checks, are byte-identical.

The motivating observation is the original reordered-service link reaching its
unchanged 30 second deadline on the desktop. This candidate has **not** yet
been compiled or timed. Passing source checks does not close that native gate.
The original 30 second deadline is unchanged.

## Exact source identities

| Input or output | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete original entropy linker | 307,121 | 7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34 |
| Complete image16 parent | 307,129 | cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c |
| Complete lookup-hoist candidate | 307,808 | 10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c |
| Original complete f8 | 2,424 | 5268798976b9b968b4424126ed1acc56fd094f15f995bf8bcfa10d404ed1aa8f |
| Candidate complete f8 | 3,103 | 8f38e278cd3f37d7d29ee706c19dfdfd6ecebbdf7d2b6d8f5cd12eac1a8cad5c |

The parent native linker is 450,560 bytes,
SHA-256 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.
No candidate native identity is asserted.

## Change and equivalence argument

The original lookup repeatedly calls the original eight-byte getter to load
the global count at workspace offset 24. It also reloads the same row name
pointer for every equal-length name byte being compared.

The candidate loads the count once, at the location of the original first
loop-condition load. It carries that value through SSA block arguments.
A row's name pointer is loaded lazily: the first query byte is read first,
then the original getter reads the row pointer, then the corresponding name
byte is read. Later bytes reuse that same pointer through SSA arguments.
There is no new workspace allocation, write, table, hash, or cross-call cache.

Both lookup bodies only call the original f13 getter, whose complete body
has no writes or calls. Consequently all workspace fields are stable during
one lookup. Removing later reads of the same already-read count or pointer
preserves their values and cannot remove a first invalid access.

The loop invariant is the original row index and unchanged table. Each
candidate row has the original row address, length test, query-byte order,
name-byte order, equality test, and first-match return. The inner invariant
adds the pointer read at its first successful query-byte load. A mismatch
advances the same row index. Successful equality returns the same complete
row address. An exhausted table returns zero. Every new invocation loads
the current count again, so construction of later symbols and weak-to-strong
selection retain their original behavior.

For zero-size queries the inner body is never entered. No query byte,
name-pointer field, or name byte is read. This also holds for the synthetic
zero-length row with an invalid name address used by the controls.
The production symbol constructor already refuses empty nonlocal names;
the synthetic case deliberately checks the stronger local lookup property.

The original insertion guard permits at most 8,192 rows. Row i occupies
[1,310,720 + 32*i, 1,310,752 + 32*i), so the complete maximum table is
[1,310,720, 1,572,864). The candidate introduces no new address and retains
the exact original getter and table arithmetic. Source controls exercise
both a last-row hit and a full-table miss at the 8,192-row boundary.

## Source controls and limits

The recorded JavaScript execution parses and interprets the complete actual
old f8, candidate f8, and unchanged f13 HIA bodies. It checks SSA definitions,
block arguments, call arity, original return/trap equality, the full immutable
source-load sequence, and every byte of the unchanged workspace.

Sixteen finite controls include empty and zero-size cases, first and later
read failures, duplicate-first-row selection, non-ASCII name bytes, a long
common prefix, and both maximum-table outcomes. Five direct semantic
mutations are rejected, including a speculative name-pointer load for a
zero-size query. These controls supplement the loop argument; they are not
an exhaustive native linker qualification.

The execution record names the actual JavaScript entry and explicitly
records that the Python command-line adapter and Node command-line wrapper
have not yet been run. The entire published JavaScript file was parsed and
its exported source-control function was executed in the functions V8
isolate. No HIA native process or PyTorch process was started.

## Use

First derive the complete parent with the unchanged image16 source adapter,
then invoke the independent candidate adapter:

```bash
python3 -I -S -B tools/current_runtime/linker_lookup_hoist_v1/source.py \
  --parent /absolute/path/to/image16-linker.hepta \
  --output /absolute/path/to/new-source-directory

node tests/linker_lookup_hoist_v1/source_controls.js \
  /absolute/path/to/image16-linker.hepta \
  /absolute/path/to/new-source-directory/linker.hepta \
  /absolute/path/to/new-source-controls-report.json

```

A native builder must include both pinned f8 files and this adapter in its
full input receipt, cold-compile the entire candidate, record its distinct
native identity, and run the original request and refusal population.
It must compare complete linked output bytes and retain the original
30 second limit. Any measured speed improvement is a later observation.

A separate decoder-cache region analysis is retained under
reports/linker_lookup_hoist_v1. That proposal is not implemented here.
