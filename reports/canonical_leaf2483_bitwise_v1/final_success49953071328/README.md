# Canonical2483 bitwise: complete six-job success, run 49953071328

The official run, all six jobs, and every required execution step completed successfully at **b57d62adb0f19168048ccecf846b258f1ae07b61**. This directory preserves the six complete official logs, untouched run/jobs/artifacts API responses, all 98 original JSON records, their exact line/byte index, the complete final join stdout summary, and the complete six archive/native-member readback records.

The finite result covers **5,118 input pairs, 15,354 bitwise matrix calls, 164 native child processes, six allocation failures, and six same-process recoveries**. It applies to the canonical2483 image below. It does not transfer qualification to 2487 or a later image.

Primary sources are [the official run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49953071328), [run.json](run.json), [jobs.json](jobs.json), [artifacts.json](artifacts.json), and the full logs listed below. [evidence-review.json](evidence-review.json) records the complete identities, source contract, cross-checks, scope, and limitations.

## Complete finite populations

| Population | Input pairs / fresh cases | Matrix calls | Native child processes | Native frames | Rejected frames | Allocation failures / recoveries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| I64 | 2,559 | 7,677 | 82 | 8,109 | 368 | 3 / 3 |
| Int32 | 2,559 | 7,677 | 82 | 8,130 | 386 | 3 / 3 |
| Both | 5,118 | 15,354 | 164 | 16,239 | 754 | 6 / 6 |

Each producer completed three original bitwise stages—fresh reference, native numerical execution, and complete replay—plus the two private-reference custody gates. Each independent reader reran its full original pure entry. Both pure-reader records retain 7,527 successful operations, 25 read-only transactions, 172 physical matrix cases, and 12 physical lifecycles per family.

The official join stdout explicitly reports the six total recoveries. The per-family three-recovery requirement and the 56 MiB resource bound are preserved requirements of the pinned complete verifier/join source. Their full archived result file was not directly opened by this reviewer. The exact observed records and the source-enforced report fields are kept separate in the audit.

## Exact image and source

- Profile: `public-leaf-canonical-handle2483-v1`; functions: **2,483**.
- HIA: **7,734,059 bytes**, SHA256 `43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284`.
- ELF: **9,396,224 bytes**, SHA256 `acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd`.
- Source commit: `b57d62adb0f19168048ccecf846b258f1ae07b61`.
- Workflow: `.github/workflows/hia-canonical-leaf2483-bitwise-family.yml`.

The cold job records 44 compilation units and 90 compiler/linker processes. Those build-only records remain separate from the 164 numerical child processes. The two family reports and final join identify the same current source and ELF. Complete source identities for the workflow and the join/verifier/population/run/transport files are included in the audit.

## Every complete official log

| Job | Complete log | Bytes | JSON records |
| --- | --- | ---: | ---: |
| cold | [job153969490616.log](job153969490616.log) | 239,335 | 43 |
| produce-i64 | [job153980178688.log](job153980178688.log) | 78,419 | 20 |
| produce-int32 | [job153980178740.log](job153980178740.log) | 78,594 | 20 |
| read-i64 | [job153986677373.log](job153986677373.log) | 58,643 | 5 |
| read-int32 | [job153991078907.log](job153991078907.log) | 58,611 | 5 |
| join | [job154000888864.log](job154000888864.log) | 57,133 | 5 |
| Total | Six complete logs | **570,735** | **98** |

[all-actual-stdout-records.jsonl](all-actual-stdout-records.jsonl) contains all original JSON payload lines in the displayed job order: **54,529 bytes**, SHA256 `25b258f15258cd1799fa7d2a6f8ed7dd4c06e734652a606dd7cc26bc884f301d`. The six per-job JSONL files retain the same rows separately.

[all-json-record-index.json](all-json-record-index.json) retains each original JSON string including LF, timestamp, one-based physical log line, job identity, byte count, SHA256, and combined-stream offset. No result/status filtering or numeric parse-and-reserialize replacement was used. A lossless integer lexer protects analysis; these 98 records contain no unsafe JSON integer token. Every non-JSON line remains in its complete log.

## Artifact and byte-comparison chain

Official upload records match the API artifact names, IDs, full ZIP sizes and SHA256 digests. Six transport records connect the one cold artifact to both producers, each production artifact to its matching independent pure reader, and both pure artifacts to the final join. The audit preserves all full ZIP/TAR/manifest identities and member counts reported by that chain.

| Artifact role | Artifact ID | Complete ZIP bytes |
| --- | ---: | ---: |
| cold | 17070948025 | 1,786,931,276 |
| I64 production | 17071674410 | 2,736,184,608 |
| Int32 production | 17071504985 | 2,736,114,906 |
| I64 pure | 17073393013 | 2,761,022,461 |
| Int32 pure | 17073458709 | 2,760,987,311 |
| join | 17073894663 | 1,788,332,028 |

The two producer and two pure archive checks contain **eight application-copy records**. The join directly selects **four cold ELF files**, two per family, and its exact complete-report field is `all_four_cold_ELF_copies_byte_equal`. Including the original cold archive, the six archive checks contain **14 application-copy records and 10 original compiler/linker-copy records**. All 24 records report complete byte equality, original EOF, and unchanged original physical state. This is not an eight-way join or 14 separately compiled applications.

[complete-archive-native-readbacks.jsonl](complete-archive-native-readbacks.jsonl) preserves all six complete original readback JSON records. Executable modes and the modes of ordinary selected copies remain exactly as reported; the audit does not conflate them.

## Final join and qualification boundaries

[complete-final-join-stdout.json](complete-final-join-stdout.json) is the **entire 608-byte original stdout JSON record**, with status:

`PASS_COMPLETE_INT32_AND_I64_BITWISE_FAMILIES_WITH_FULL_PURE_READBACK`

The workflow writes its larger final report to `runner-temp/hia-canonical-leaf2483-bitwise-family/evidence/complete-two-family-final.json` inside the final artifact. This reviewer did **not** download the multi-gigabyte artifact ZIPs, decompress their TARs, or directly retrieve that larger JSON body. The original official logs record those CI archive checks; the audit explicitly separates those observed records from the fields enforced by the completely fetched pinned join source. It does not manufacture a reconstructed “observed” full report.

The join and pure readers report no new native or Torch execution. The finite bitwise population succeeds, while the pinned full-report contract retains `full_bitwise_compatibility_contract="HOLD"`, `runtime_qualified=false`, `general_dtype_promotion_qualified=false`, `general_autograd_qualified=false`, and `full_pytorch_rewrite_complete=false`. The original replay's layout fields are preserved verbatim; universal default-layout compatibility is not inferred. Earlier failed/cancelled runs keep their historical conclusions.

This packet was prepared through independent hosted GitHub API/log/source reads and static JavaScript checks. No Python, native executable, compiler, linker, Torch, or pure numerical reader was executed by this reviewer. Every saved evidence blob was fetched in full and compared to its intended complete text before delivery.
