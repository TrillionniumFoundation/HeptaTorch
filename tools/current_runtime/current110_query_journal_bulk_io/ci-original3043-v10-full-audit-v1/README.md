# Complete original v10 failure audit

Run 52915476365, job 163822823874, artifact 18311049583 belongs to
commit `53254ee97add2aa67d727801f0f57b9fa8057888`. Its original ZIP is
291,150,750 bytes with SHA256
`fcb02d96196f2d2b2b6e05df452186e6b90b09be50c6b9f0aa797d3e9e5e7537`.

Every one of its 18,330 ZIP members was read to EOF. The audit recomputed
every CRC, uncompressed size, SHA256 and Git blob identity over all
1,381,354,596 decoded member bytes, checked unique relative names, and
re-read the complete unchanged ZIP. It also decoded every retained request
and response frame in all 14 native/replay sessions, binding every complete
event to both complete frame byte strings.

Both workers timed out at the original 1,200-second limit with exit -9.
They each completed three batches: 128, 256 and 384 cumulative matches,
with zero reported mismatches. For all six completed client/batch pairs,
the complete native and replay event/request/response streams are identical;
both terminals have exit0 and clean EOF. This does not qualify the missing
remainder of either original3043 run.

| Fourth-batch evidence | Matching client | Canonical client |
| --- | ---: | ---: |
| Complete event/response frames | 100,324 | 83,708 |
| Complete requests written | 100,325 | 83,709 |
| Unanswered final request | opcode147 | opcode96, query7, action2 |
| Last captured next_node | 3,581 | 3,017 |
| Last full Owner census label | case-502-before-to | case-483-backward-0-after |

All four partial binary streams end on frame boundaries. The final complete
request in each stream has no response or event. Neither fourth batch has a
terminal transport report or a replay session, so no fourth-batch match or
complete original3043 pass is inferred. The original worker reports retain
their failure, both EOF records and all descendant-cleanup observations.

The first three batches finish at next_node 3,887, 3,876 and 3,887. The
complete per-census watermarks and all per-action frame populations are
retained. The original frame records contain no time or child-CPU samples;
this audit therefore reports no invented per-action timing or dynamic
journal-call count. Separate bounded measurements are needed for that cost.

## Complete byte custody

The 8,701,886-byte custody gzip expands to a 122,757,120-byte tar. It retains
40 complete selected original failure records, including both full failed
reports, complete inventories, stdout/stderr, worker and descendant custody,
all completed transports, and every fourth-batch request/response/event
byte. Five additional complete audit documents retain the 18,330-member
census, all 9,870 captured Owner census watermarks and the audit report.

Every logical file is listed in the embedded manifest and retains its exact
bytes, digest and original local file version. All 45 logical files were
reconstructed and compared in full after compression. The complete original
291 MB ZIP is separately identified and was fully audited; this selected
custody archive does not claim to embed that entire ZIP.
