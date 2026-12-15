# Complete Int32 and original I64 reductions on complete2400

This directory is a source-only candidate until its complete independent numerical
workflow passes. A successful source check or complete2400 cold build does not
qualify these numerical populations. It does not claim a complete PyTorch rewrite.

The sole receiver is `nestedint32trianglereduction_2400`, admitted through the
whole `tests/nested_options_int32_triangle_reduction_v1/binding.py` source,
all original source inverses and both original cold build artifact populations.
No earlier I64, Int32, triangle or logical numerical result is transferred.

## Complete populations

| Family | Physical inputs | Regular reduction records | Invalid axes | Successful regular outputs |
| --- | ---: | ---: | ---: | ---: |
| Original I64 omitted-dim | 1263 | 5052 | 0 | 4922 |
| Original I64 single axis | 1334 | 108368 | 480 | 107776 |
| Original I64 multi axis | 489 | 47694 | 660 | 45342 |
| New Int32, all three geometries | 3086 | 325275 | 2060 | 321811 |

The Int32 denominator includes 306330 expansions of the original selections and
18945 additional omitted-dim keepdim / empty-tuple requests. Sum and prod each
exercise default promotion to I64, explicit I64 and explicit Int32 output.
Amin and amax retain Int32 output and no explicit dtype overload. Separately,
39 real pinned Torch calls record unsupported prod tuple/omitted-keepdim and
extrema dtype overloads. Empty selected extrema produce 3464 regular exceptions;
all 2060 invalid axes are measured by real Torch before native execution.

All original ranks 0 through 64, dense/gapped/permuted/broadcast/overlap/singleton
layouts, empty shapes, both dimension signs, scalar 0/-1, duplicate normalized
axes, full 64-bit dimension/stride values and original fixture order remain.
Int32 physical data uses four bytes, INT_MIN/INT_MAX and wrapping vectors.
Geometry remains full 64-bit; source inverses explicitly prevent converting the
original maximum singleton and empty strides to 32-bit.

## Complete original I64 execution

All 28 original Python files remain retained byte-for-byte. Ten entire active
entry programs execute through `i64.py` and `entry.py`. Exactly four complete
entry derivations replace old build admission calls and the old function-count
identity. Every non-main function and class remains unchanged; source inverses
recover the entire originals. The dimension qualifier's complete physical
module executes with its explicitly recorded receiving binder object.

All original native matrices, scalar and dimension lifetimes, every refusal,
full input-owned bytes, retained output Storage/Version evidence and pure raw
replay remain. The old scalar/axis/multi opcodes 148/151/152 keep their old I64
domain; 11 additional Int32 wrong-domain controls verify that boundary.

The original dimension resource program still executes all 16 real 128 MiB
output refusals under a real 56 MiB process limit and its full 64-operation
same-process recovery. The original multi control program preserves its two
native processes, 66 frames, 53 rejected transactions, four late rollbacks,
two actual allocation failures and recovery. There are 576 original I64
native processes, with no sampling or case limit.

## New actual native and Owner evidence

The complete original multi numerical case body is reused with only the 60016
command helper, batches of 32 rather than eight simultaneous outputs, and
actual output dtype in the output-alias recipe changed. The whole original
Run transport, full error/readonly Owner capture, input witness, object
identity and numerical acceptance machinery remains. The metadata reader
accepts exactly the actual Torch I64 or Int32 output dtype and width.

The main Int32 driver executes 97 matrix processes and one protocol process.
It preserves all 29 selected input/output alias lifetimes, all 321811 regular
successful output physical snapshots, all input descriptor/geometry/data/
Version bytes, and every selected-empty/invalid-axis rollback. The extra
protocol process executes 255 frames, 215 refusals, 18 wrong-dtype inputs,
72 wrong-dtype requests, all 39 actual unsupported overloads, nine late
rollback transactions, and two successful results with output aliases that
survive base release, one for each output width.

Two additional native resource sessions use the unchanged actual 56 MiB
RLIMIT_AS. They exercise 56 genuine result allocation failures across both
output widths, ranks 3 and 64, keepdim and empty/nonempty source shapes. They
also cover eight empty-extrema refusals, 24 output-count refusals and 32
canonical-stride overflow refusals on empty inputs. Every individual source
dimension remains within the unchanged 262144 raw constructor limit. Each
session must then execute the complete 128-output recovery matrix in the
same process. Limits, mapped executable, original framed streams and full
Owner bytes are retained. No retry with more memory or expected-refusal
substitution is permitted.

The independent pure reader decodes complete requests/responses, validates
first-error precedence and rollback, computes signed integer arithmetic with
32/64-bit modular output, and requires every successful result to match an
actual pinned Torch snapshot. It reads every compressed Owner member, checks
its complete bytes/hash and original frame boundary, input stability, every
physical regular output and all resource geometry without expanding large
broadcasts. Input/output aliases retain their actual Storage and Version.
Twelve semantic mutations of an actual successful frame must be rejected.
Pure readback never executes HIA, the native executable or Torch.

## Actual private oracle and entry custody

New references run in the fixed official CPU Torch 2.15.0 build, commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one thread. The original
I64 collectors and reference bodies execute whole and unchanged. A complete
process-tree supervisor retains actual PID/argv, terminal status, EOF, clean
descendants and all streams; the new reference additionally retains loaded
package identities and maps before/after and the held lock. The shared oracle
lock is outside the private installation. The enclosing numerical workflow
must verify the complete private installation before and after these stages.

`execute.source_check(inputs=None)` returns the full source-only preflight.
`execute.execute(stage, inputs, application, prefix, wheel, binary, baseline,
references, native, output)` executes all 18 mandatory numerical stages.
Only seven actual native leaves use the outer stage native-image admission
field. Pure readers bind the same image through ordinary report fields and
do not increment native execution counters. The complete workflow therefore
has 20 stages including private before/after, 676 real native child processes,
6172 fresh/main input records and 486389 regular reference reduction records.

## Source admission and review

The strict directory census is 22 Python files. Seven physical file derivations,
four whole original I64 entry derivations, the complete seven-dtype physical
observer inverse, twelve authored source identities and all original dependency
identities are recorded in `source-edits.json`. Entire callable CodeTypes
are compared before and after execution. Every output retains complete
physical original sources, complete virtual I64 entry bodies and their inverse
proof. Source-only preflight checks all populations and twelve counterexamples;
it never claims a numerical result.

The full source and cold-build workflow for complete2400 must be preserved,
including its 46 source pins and 472 assertions. The separate numerical
coordinator and workflow belong outside this directory so the 22-file census
cannot silently omit an added entry.
