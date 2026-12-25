# Complete SOURCE batch: exact unit parse reuse candidate

This is a local SOURCE performance candidate for the existing nine-stage shared-UA
batch. It does not activate a workflow or change any source unit, client, native
tool, physical input reader, numerical population, toolchain limit or deadline.

## The confirmed source hotspot

The fixed old eight-stage batch (9b9442a2) and the nine-stage batch (e0c0cd9a)
call every original stage producer and then its complete independent reader.
Each producer performs one construct, one calculate, and returns its original
read_source, which performs another calculate. The outer checked_read performs
the third calculate. Each construct begins by fully reading its parent.

On the complete successful path, the eight-stage run therefore enters the Conv
reader 32 times and batch-stage calculate functions 136 times. For nine stages
the counts are 36 and 171. The separate batch read enters Conv another 8 or 9
times and batch-stage calculate functions another 36 or 45 times. These are
structural call counts, not measurements of the failed execution, stage timings
or evidence that an indexed stage report completed its independent read.

The source of these counts is the complete body of all nine actual producers,
both fixed batch programs, and the original Q commands/run functions. The limited
static finding records their exact identities. No previous closed entry, large
SOURCE body, terminal or artifact was replayed.

## Candidate boundary

The original stage bind/run_source/read_source functions remain fixed. The
candidate keeps their calls, all physical R.complete reads and three identities,
every whole report comparison, both original A.check_sources calls, and the
separate batch reader. Original aggregate parsing always executes. The fixed
builder check_sources still checks actual physical aggregate/unit bytes, the
complete runtime body cover, exports/imports, signatures/effects, providers,
dependency DAG and the original limits on every invocation.

A scoped helper decorates the existing A.module loader. It still compiles and
executes every original whole module, and only wraps parse_source for modules
whose complete bytes equal the fixed original builder75f3101e. Successful
unit=True parses may be reused under a complete bytes key. Changed bytes,
non-bytes arguments, non-True unit values, aggregate inputs, changed parser
dependencies, and disabled contexts call the original parser directly.
Exceptions are not cached or swallowed.

The saved parse has only immutable leaves and tuples. Every return reconstructs
all mutable dictionaries, the export list and callee sets. Original CALL token
insertion order is retained when rebuilding sets. No returned mutable container
aliases the cache or another return. Finally restores A.module, deactivates
escaped parser wrappers and clears all cache entries, including on failure.

The assignment of A.module is inside the protected try; nested finally restores
the original loader and clears/deactivates the cache. A single context baseline
also binds re/compile/match/findall/fullmatch/M across all fresh builder modules.
The complete pre-peer-fix helper, batch and input are retained under
before-peer-fix/. Their original missing disclosure, assignment window and
regex-flag guard are documented and exactly inverted in the final derivation.

At most128 keys and32MiB of raw keys are retained. This is an internal cache
admission bound, not an increase of any original toolchain limit or a bound on
total Python heap use. Parsed bodies and Python containers also occupy memory.
Actual memory use, time saved and fit within600 seconds remain unmeasured.

## Complete input and output contract

Nine exact program literal edits reconstruct the complete candidate and invert
to e0c0cd9a. Five complete input field edits reconstruct and invert the input.
The new runtime has849 descriptors,115 Python files and101,767,345 declared
bytes: every old descriptor except the replaced batch self is preserved, and
only the new batch self and one explicit helper are added.

The public bind still returns five slots. run_source/read_source still take
(bound, scope, output). CLI remains --mode run|read --repository ROOT
--input INPUT --input-sha256 SHA --scope SCOPE --output SCOPE/source-cascade.
The input's profile/schema, nine stage_rows, base Conv, original14 limits,
qualification flags and process_seconds600 are unchanged. The complete batch
report and success stdout now explicitly disclose unit_parse_reuse: the exact
helper pin, static policy and cache admission bounds. No hit counters or timings
enter this deterministic report, so run and independent read retain exact-value
comparison. No performance qualification is asserted by the policy.

All original stage report/code bodies and source82/client14 output algorithms
remain; the batch report still contains the actual new input fact. Fresh output
paths/stat facts from different executions are never represented as byte-equal.
Original output/report equality must still pass at runtime. Original failure
preservation and the permanent600-second main deadline remain unchanged.

## Review status and execution boundary

The final author static review passes850 checks over23 specified whole inputs,
1,936,993 bytes. It covers complete program/input inverses, function mappings,
the original recursive call topology and the precise pure-parser interface.
It does not read all849 runtime bodies, run CPython, execute original SOURCE,
compile/link HIA, run native numerical cases or establish a performance gain.

The replay entry API is Function(entryRaw)()(IO,H). It independently reproduces
the complete sealed static finding. Root owns any subsequent caller/input cascade,
publication and actual execution. This package contains no YAML or activation,
and does not change the previous failed eight-stage execution.

All original600-second run/read deadlines, outer process supervision, required
whole evidence and actual complete readback remain mandatory. A static parse
reuse proof is not a claim that the full batch will fit those limits.
