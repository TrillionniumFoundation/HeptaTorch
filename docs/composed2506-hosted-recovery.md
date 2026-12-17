# Recovered original hosted evidence for 2506

All six original hosted artifacts have been retrieved, reconstructed to their
original complete ZIP identities, independently read through every archived
member, and saved in the owner's Library. The
[public recovery record](../tools/ci/composed2506-hosted-recovery-v1.json)
binds the original artifact IDs, all 40 transport artifacts, complete chunk
offsets and hashes, original report bindings, and the saved private index.

This closes the artifact transport and independent readback step recorded in
the [2506 status](composed2506-status.md). It adds no numerical execution and
does not qualify a successor image or promote the default runtime. The
[original hosted completion record](../tools/ci/composed2506-hosted-completion-v1.json)
continues to identify the six actual numerical jobs and their unchanged
results.

## Exact image and original artifacts

Every independent readback binds the same 2,506-function, 45-unit image:

| Product | Complete SHA-256 |
| --- | --- |
| HIA source | `e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14` |
| Native ELF | `cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1` |

| Original population | GitHub artifact ID | Original ZIP bytes | Raw parts | Archived entries | Regular files |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core | 17007033421 | 670,108,594 | 7 | 109,709 | 108,318 |
| Chained layouts, 1,692 cases | 17008611171 | 686,256,858 | 7 | 112,239 | 111,253 |
| Original chained graph, 1,032 cases | 17007965867 | 625,218,479 | 7 | 69,176 | 68,340 |
| Original direct graph, 2,088 cases | 17006599786 | 667,918,035 | 7 | 119,757 | 118,643 |
| Original layout graph, 112 cases | 17007202711 | 559,410,739 | 6 | 12,018 | 11,003 |
| Original Version graph, 60 cases | 17007508084 | 557,978,717 | 6 | 9,281 | 8,526 |
| **Total** | | **3,766,891,422** | **40** | **432,180** | **426,083** |

The complete regular-file streams total 13,727,390,217 bytes. These archive
totals include inputs repeated across different original artifacts; they are
not counts of unique repository files or completed PyTorch contracts.

## Transport and independent verification

The read-only
[transport workflow](../.github/workflows/hia-evidence-transport.yml),
[run 49822659166](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49822659166),
read the six existing artifacts. Its exact checkout is
`74e5e1a7f2fc5cfde1789ab82411e7b145be6916`. It preserved each original ZIP's
raw bytes in ordered chunks of at most 96 MiB. Each separately uploaded
wrapper contains exactly the raw chunk and the complete transport manifest.
No original artifact was replaced or modified.

Local recovery verified each wrapper's complete GitHub size and SHA-256,
both ZIP members' CRCs, every manifest binding, and each chunk's complete
size, SHA-256 and offset. It checked the complete previously reconstructed
prefix before each append and the complete resulting prefix afterward.
The final prefix for every group matches the fixed original ZIP's complete
size and SHA-256.

The pinned
[independent original-artifact reader](../tools/ci/read_composed2506_artifact_v1.py)
then verified all original outer ZIP member CRCs, the compressed archive
identity, complete gzip streams and footers, and every PAX member against
the original manifest. Member paths, kinds, modes, links, lengths and full
file contents are retained. It also checked the original build, reference,
native, replay and terminal-report bindings applicable to each population.
All six reader reports have status
`PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_REPORT_BINDINGS`.

The reader used for these results has complete SHA-256
`515046258f56c28eaaf750ea5a28ef4635641afa915c1a1976acaf8957b1d5b7`.
The public record binds its complete input identity and the unchanged
completion and transport-request records.

## Durable owner evidence and cleanup

All 40 verified wrapper ZIPs were actually saved to the owner's Library.
Every successful save response, returned extended attribute, Library file
identity and complete local byte identity was checked before that wrapper
was appended and removed locally. A separate complete archive for each
group preserves the selected original reports, process records, chunk
verification, successful save receipts, append proofs and custody sources.
Those six archives and their six reconstruction indexes were also saved.

The final owner index,
`HeptaTorch_2506_Hosted_All_Six_Recovery_Index_20261216.json`, contains all
six complete group indexes and their actual save records. Its complete
identity is 483,898 bytes and SHA-256
`8722865d6bfa21e5995fdfa8b7a0d987e99b684e89cff0905c5c1c5b4f57f5df`.
It was saved successfully, all returned extended attributes were applied
and checked, and its complete local bytes were rehashed afterward. Private
Library IDs remain in the owner index rather than the public repository.
The saved Library copies were not separately downloaded again; the proof
records that limit explicitly.

Only after the relevant saved index and complete reconstruction proof were
verified were the corresponding temporary original ZIP and wrapper ZIPs
removed locally. The selected reports, actual process receipts and compact
indexes remain available. The earlier connector failures and the resource
pause before the final three groups remain separate operational records.

This recovery did not execute HIA or Torch, change a numerical expectation,
rerun the six jobs, or transfer their results to another runtime. The
whole-PyTorch acceptance contract remains unchanged.
