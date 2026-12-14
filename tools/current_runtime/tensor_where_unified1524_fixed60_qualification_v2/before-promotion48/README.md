# Finite where48 qualification source

This independent observer targets the actual 1486-function candidate whose complete source SHA256 is `d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a` and whose independently linked image SHA256 is `0a1700ee40498fb81cb759922f43f82df4012349aea5bf2a598cb87d942e46b5`. Source and build receipts are bound in full. This observer's preparation, SOURCE checks, numerical execution and independent replay are separate gates; writing these files is not evidence that any of those gates has run.

## Unchanged reference and exact coverage

The original 48 measured records stay byte-identical and ordered. The reference contains 45 successful operations, two broadcast errors and one constructor error. This candidate has a narrower, explicitly recorded domain:

| Original records | Treatment |
| --- | --- |
| 0–39 and 41–43 | 43 numerical comparisons, including all six public dtypes, 12 non-C outputs, three empty outputs and nine opaque raw-Bool cases |
| 44–45 | Two matching broadcast refusals, including unchanged whole committed Owner |
| 46 | F32/F64 to F64 promotion succeeds upstream; candidate status 2 is an unsupported-domain refusal and is not numerical parity |
| 47 | I64/F32 to F32 promotion succeeds upstream; candidate status 2 is an unsupported-domain refusal and is not numerical parity |
| 40 | Upstream condition construction fails before any Tensor exists; reference-only, with no fabricated native execution |

The two promotion records retain their complete successful upstream outputs. No row is removed, rewritten as an upstream rejection, or counted as numerical success. Full 48-case compatibility, whole upstream schema closure and default-runtime qualification remain false.

## Complete physical observation

There is one child for each of the 47 constructible original cases and one separate protocol child. Every numerical result retains all 17 observed fields for the three inputs, result, detached alias, survivors and empty Version witnesses. Native capture, raw request/response framing, gzip Owner CAS, ordered events, readonly checks, whole-Owner rollback and exact final record census reuse the complete parent modules.

The original rank-N output and detached alias remain intact. A temporary rank-1 alias covers the complete fresh dense physical Storage for the fill witness. Before using it, the observer checks that the original shape/strides enumerate each physical element exactly once; non-C logical order is independently checked against the original physical bytes. The proxy has its own descriptor, shares the exact Storage and Version, and is released before the original result pair. All eight Storage and Version words are checked at reference counts 2, 3 and 2, with the single observed Version increment. The original interleaved release orders remain 22 alias-first and 21 output-first.

The planned 1,885 snapshot comparisons include 172 additional proxy snapshots; the original reference denominator remains 1,587. These are planned counters until an actual native or replay result establishes them. The protocol plan contains 83 refusals, including eight late failures; it does not qualify internal allocation failure points or OOM.

## Source lineage

All 195 predecessor files and their physical modes are preserved. Replaced files are retained under `before-where48`, with complete forward and inverse edits in `where-successor-derivation.json`. Unchanged historical files remain complete for provenance; their masked-scatter case counts and old controls are historical, not active where expectations. The active entry points are `admit.py`, `cases.py`, `gate.py`, `qualify.py`, `source_controls.py` and `build_binding.py`, together with the unchanged native capture, arena, observer and wire modules.

The new SOURCE entry checks the complete source/build/reference bindings and only the changed projection/proxy controls. It does not rerun the preceding 700 observer controls, the previous 32 record mutations, the HIA SOURCE matrix, Torch or any candidate. No previous numeric qualification is transferred.
