# Actual page-stack probe results and preserved failures

This checkpoint records two real PyTorch reference runs and all five independent native probe runs. The original 208-case population, its integer-word comparator, the 112-case copy matrix, and every declared resource limit are unchanged.

| Role | Complete cases / sessions | Observed | Result |
| --- | ---: | ---: | --- |
| PyTorch copy reference | 112 | 112 | Genuine reference observation passed |
| PyTorch fixed reference | 208 | 208 | Genuine reference observation passed |
| Legacy native copy | 112 | 80 | Worker observation gate failed |
| Current native copy | 112 | 80 | Worker observation gate failed |
| Matching-client native copy | 112 | 80 | Worker observation gate failed |
| Legacy native fixed matrix | 208 | 208 | All 208 comparisons passed |
| Current native fixed matrix | 208 | 208 | All 208 comparisons passed |

The fixed matrix compares all integer words, including NaN encodings, signed zero and infinity, together with metadata, identity, exception type/message and warnings. Both native reports contain no imported oracle modules. All 752 native sessions completed their full Owner cleanup and fresh wire replay checks. Those successful cleanup checks do not turn the three failed copy populations into numerical passes: their comparators were not reached.

The actual reference binder used the unchanged production reference validator on both real reports, recorded all 3,635 whole input reads and generated five exact request/launch pairs. The only launch adaptation is the actual reference data in stdin. Worker, comparator and replay limits remain 330, 30 and 10 seconds; the explicit outer probe profile remains 420 seconds, 4 GiB, nice 19.

## Remaining copy blockers

Each native copy role reaches only 80 of the required 112 observations. Sixteen dense/empty rank-5 and rank-64 gradient cases fail at retain_grad after a successful public copy. Another sixteen strided gradient cases fail while constructing a high-rank view from a low-rank root, before the copy. The current run reports status 7 for the eight Float32 strided cases and status 9 for the eight Float64 strided cases. The no_grad labels describe the later copy context; they do not change when input-view construction occurs.

Current and matching roles record 384 of the required 448 raw wrong-version refusals because sixteen cases stop at input construction. Legacy declares no such raw-version population. No case was removed, renumbered or reclassified to satisfy the gate. The three complete actual failure reports, worker reports, process records and original streams are retained.

Three existing full Owner snapshots are included for diagnosis. The retained-gradient example is labeled `after-public-copy`, frame 64. The two strided examples are labeled `root-created`, frame 4. Each is a complete 436,880-byte Owner captured by the original run; compressed file bytes, original MCP version/EOF records, indexes and censuses are preserved. They are not renamed to imply an unobserved later state.

## Complete report transfer

The full original records include 21 JSON files totaling 21,386,153 bytes. A bounded transport helper read every byte twice, verified immutable versions and exact hashes, and packed them without changing their contents. The root independently checked each single zlib stream, checksum, raw extent and EOF, parsed physical metadata as exact integers, and recovered the exact original JSON files. The transfer ran no native test and granted no qualification. Its complete source, request, original execution records, archive and independent decoder are included.

These finite results supplement the existing original 1,799-case numerical and 24 MiB resource passes. Full unified SOURCE, the original 32 and full 3,043 integration gates, high-rank copy-gradient parity, and repository-wide PyTorch parity remain open. All original failed results remain available alongside the passes.
