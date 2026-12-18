# Complete original Generator131 archive preservation

Both historical archive files are now saved in Library and independently downloaded and read in full. This commit records byte transport and preservation. It performs no new numerical execution and does not change any historical run, failure, or unknown outcome.

| Original archive | Compressed bytes | Original files | Original file bytes |
| --- | ---: | ---: | ---: |
| Original 96 | 17,228,048 | 1,588 | 393,774,539 |
| Remaining 35 | 25,427,884 | 49,152 | 430,916,582 |
| Total | 42,655,932 | 50,740 | 824,691,121 |

## Complete original bytes

- Original 96: `HeptaTorch_Generator131_LookupHoist_DesktopOriginal96_CompleteOriginals_v2.tar.xz`, SHA-256 `47de50ee215b99696cff4a656bd5375e89cc7a8c4ed6836697f1b94973644e39`.
- Remaining 35: `HeptaTorch_Generator131_LookupRemaining35_CompleteOriginals_v1.tar.xz`, SHA-256 `283e8b53b47ed981f535dec95e21c496ddbcfecdf0d286b4a2920feb11b9892a`.

The exact Library IDs, file IDs, names, sizes and version receipts are in [the summary](summary.json) and each archive's `library-create.json`. The full compressed files retain every original archived file, including the complete original execution reports and inputs.

## Full readback

The fixed original census producer and its original successful terminal/complete output are preserved in [complete-readers-v1](../complete-readers-v1/). The new reader verifies one entire CRC64 XZ stream and EOF, the complete TAR SHA, every member SHA and mode, all original member metadata, and the embedded original manifest. The complete member censuses are preserved as gzip JSON. The second pass downloads each saved Library file to an independent inode and repeats every member check, then compares the complete censuses and verifies every returned Library xattr.

- [Original 96 full readback](../complete-original96-v1/report.json)
- [Original 96 Library readback](../complete-original96-v1/library-full-postread.json)
- [Remaining 35 full readback](../complete-remaining35-v1/report.json)
- [Remaining 35 Library readback](../complete-remaining35-v1/library-full-postread.json)

## Transport provenance

The previously committed whole prefixes were reconstructed from all original Git records and fixed byte offsets. Only the missing tails were uploaded through the already authenticated ordinary GitHub API. The unique remote transport `1a286fac242-774e-3fd3` completed with exit code 0, 9,803 stdout bytes and zero stderr bytes. Its 21 intervals contain 21,831,356 bytes; all 43 API calls completed and all uploaded intervals were read back in full. Both original remote files retained their complete SHA and physical identity.

[The final transport report](transport/report.json), complete raw streams, request, terminal and independently checked join are preserved here. Immutable evidence commit `751a0b0466e79b96167b29c0c8f723246f725e8c` on `evidence/prior-state-original131-transport-v6` contains every tail blob and the earlier complete prefix recovery records. The earlier ordinary Git/curl failure, HTTP 503 failure, fenced unknown attempt and HTTP 403 partial attempt remain recorded with their original outcomes.

The archived historical execution scopes remain those of their original reports. This preservation does not qualify another machine, image, source tree, or current joint gate.
