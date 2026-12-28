# Original two16 and full3043 execution records

This package preserves three completed executions on native SHA256 4966179e8b54e5fe2dd1911e70288b6a5a34b7933fdfba7babef754fe6e0bca6 (16,773,120 bytes), with source index 41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0. Both clients matched all 16 frozen complex leaf identity cases. The matching client's complete original 3,043-case run matched 544 cases and differed in 2,499 cases across 4,543 fields. Its original exit code is 1 and its status remains FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES. It completed every case, all 24 batches and all 48 child processes without an outer timeout; outer stderr is empty.

The two16 runs completed in 71.799345 and 71.531783 seconds, and full3043 in 795.544663 seconds. All retain their original 1,200-second / 4 GiB cgroup budgets, original 128-case batching, 30-second native requests and 10-second replay. Together there are 26 batches, 52 clean child processes, 697,187 complete frames and 15,507 complete Owner observations. The original 64 compile processes and link all exited 0 under the original 600-second / 4 GiB cold budget and original 14 limits.

The exact same frozen 93,185,648-byte reference and original strict comparison were used to compare the archived prior 179/3043 result with this 544/3043 result. All 179 prior matches remain matched; there are 365 new matches and no regressions. Of the remaining failures, 2,302 complete observations are byte-identical to the prior result, while 197 changed but still differ from the reference. Both focused16 observation files are identical to one another and to their corresponding observations in the full3043 run.

## Complete remaining-failure classification

These groups partition all 2,499 failed cases. They describe actual observation stages and errors; they do not prove source defects or promise that opening an admission check will make a group pass.

| Observation cluster | Cases |
| --- | ---: |
| complex32_source_all_ranks | 257 |
| complex64_128_highrank_source_typeerror | 196 |
| complex64_128_source_status7 | 100 |
| complex64_128_to_status5 | 202 |
| float32_64_postforward_fields | 28 |
| float32_64_to_status7 | 344 |
| float8_source_all_ranks | 1028 |
| half_bfloat16_highrank_source | 196 |
| integer_bool_postforward_fields | 148 |

NEXT_WORK_INDEX.json lists all case IDs by disjoint cluster. The complete archived NEXT_WORK.json further groups every cluster by source/target dtype, rank, original case group, view and differing field, and includes each observation's exact identity. CENSUS_SUMMARY.json contains the complete grouped census. The archive includes all 2,499 full case records and all 4,543 field identities, the unchanged full original 189,903,313-byte DIFFERENCES.json and complete 3,043-row old-to-new delta. Precision owns the existing half/bfloat16 high-rank196 implementation; root is independently auditing the 344 F32/F64 to/status7 cases. Other clusters require source inspection and coordination with Cast93 before implementation.

## Record scope and exact reconstruction

The archive contains both exact execution-interpreter byte files, retained solely for the unchanged receipt verifier to hash without executing them. It also contains complete original reports, observations, differences, all checkpoints and evidence, original numerical controllers and current whole control inverses, full reference observations and authority, genuine operator request/launch/cgroup/stream/terminal records, cold-build metadata and all65 product-readback records, collector V1 failure and V2 success, full physical read indices and decoded Owner identities, and all old179 comparison inputs. Identical byte payloads are pooled without removing any original path or identity.

The 986,367,191 bytes of original native artifacts remain at their original host paths. Large raw Owner memory and raw wire payloads are not duplicated in this compact package. Their complete per-file identities, per-batch transport/Owner metadata, and independent whole-byte/full-frame/all-eight-table verification are included. Collector V2 actually read all originals and recomputed every original/replay frame and Owner table; its verification passed in 36.579291 seconds. No original file was deleted or moved.

The first publication default CLI also failed because its archive omitted these two interpreter byte dependencies. That full failed CLI/build record, original archive index and verifier are retained; this version adds the exact original dependencies without changing the verifier.

Collector V1 failed after completing its original reads because its newly added census formatter shadowed the regex module with a receipt dictionary. Its complete failure, code, streams and exact V1-to-V2 correction remain in the archive. No native test was rerun to fix that read-only reporting error.

## Portable verification

    python3 -I -S -B VERIFY.py

This reconstructs every included original byte, executes the exact frozen comparison for all three populations, checks original cgroup receipts with the pinned record verifier, and recomputes the complete old179 delta and all2499 census using the unchanged original collector block. It preserves full3043 FAIL. It runs no compiler, linker, native executable or Torch and grants no new behavior qualification. Its declared verification run uses a separate 600-second POSIX 4 GiB address-space limit.

Use --verify-host-artifacts on the original host to hash every file in the complete physical index again. This optional check is separate from the already completed full original collector.

RECORDS_INDEX.json identifies every original path, byte count and SHA256. Data files are canonical base64 chunks of one zlib stream. The decoded stream starts with HTREC001, a little-endian u64 JSON-header length and the complete identity header. Each unique payload follows as a little-endian u64 length, 32 raw SHA256 bytes and the exact original bytes. VERIFY.py rejects omissions, duplicate payloads, trailing data, corrupt pins and nonmatching results.
