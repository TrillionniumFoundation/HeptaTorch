# Separate complete v11 word-copy failure audit

Run 52920443069, job 163838980367, artifact 18314946423 belongs to
commit `39bc72673a2d067a3f1fd392942afb94046ee6e1`. Its original ZIP is
184,901,988 bytes and matches GitHub's complete artifact SHA256:
`4ce7bb3a4f130070750bf288b53036455c5b28491d53c3945970268687feb3a6`.

All 11,627 ZIP members, comprising 992,654,925 decoded member bytes, were
read to EOF and independently checked for CRC, size, SHA256 and Git blob
identity. Every recorded event in all ten native/replay sessions was bound
to its complete original request and response bytes. The original whole
ZIP was re-read unchanged after the audit.

The matching and canonical workers each timed out at 1,200.054 seconds
with exit -9. Each original stdout records two completed batches, reaching
256 matches and zero mismatches. All completed native/replay stream pairs
are byte-identical and both terminals have exit0 with clean EOF. The absent
remaining 2,787 cases per client are not treated as tested or passed.

| Third-batch evidence | Matching client | Canonical client |
| --- | ---: | ---: |
| Complete event/response frames | 56,328 | 31,353 |
| Complete requests written | 56,329 | 31,354 |
| Unanswered final request | opcode96, query7, action2 | opcode41 |
| Last captured next_node | 2,021 | 1,131 |
| Last full Owner census label | case-322-backward-0-after | case-292-after |

Each final request is complete but has no response or event. There are no
trailing partial-frame bytes, no third-batch terminal transport report and
no third-batch replay. The reports preserve the actual timeout, whole failed
result, both EOF observations and descendant cleanup. These outcomes are
independent of v10's three completed batches and of all capacity workflows.

The original records do not contain frame durations or per-action child CPU.
No timing breakdown or exact dynamic journal invocation count is inferred
from an action name or case label. Complete action populations and all 6,163
recorded Owner census watermarks are retained for subsequent diagnosis.

The 5,072,497-byte custody gzip expands to a 64,819,200-byte tar containing
41 complete logical files. Those include 36 original selected failure
records and five complete audit documents. Both failed worker reports,
inventories, all completed transports, full third-batch wire/event streams,
worker and descendant custody, and last complete Owner censuses are retained
without truncation. Every logical file was reconstructed in full and checked
against its manifest. The separately identified original 185 MB ZIP was
fully audited; the selected custody tar does not claim to embed the whole ZIP.
