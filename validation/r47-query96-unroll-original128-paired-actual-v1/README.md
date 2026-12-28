# Query96 unroll: original 128-case paired diagnostic

The new unroll-only image `b28899bee1798ac63dcb1f9c982e617afc31599aba179d9b9274dbbffd09b28e` completed the unchanged original fifth batch, IDs 512 through 639, in **222.56537170999218 seconds** under the original **1200-second / 4-GiB cgroup**. All 128 cases matched, with zero differences or errors, complete Owner capture, and full same-image replay. The source index is `7ce1dd7140cc4969613f1d9352b1d09b7146aeaef5beafffdb6c6f29847c2973`. No direct-loop, address-inline, or FP8 increment is included.

The original 13 helper definitions, 12,094-byte numerical/Owner/observer/replay tail, 14,382-byte observer, original case order, reference, comparison rules, and per-child budgets remain unchanged. The completed prefix independently parsed all 64 new ELF objects and recomputed all stack paths before execution: maximum path 459408 B, required 463504 B, sum of frames 9048928 B. The earlier b816 stack result was not transferred.

| Observation | Baseline b816 | Unroll b288 |
| --- | ---: | ---: |
| Whole diagnostic wall | 250.8448177849932 s | 222.56537170999218 s |
| Capture native-child CPU | 95.76 s | 85.86 s |
| Capture 96/7/2 CPU | 61.25 s | 52.92 s |
| Replay native-child CPU | 93.73 s | 85.43 s |
| Replay 96/7/2 CPU | 59.99 s | 53.15 s |

This single paired observation reduces wall time by 11.2737%; query CPU decreases by 13.6% in capture and 11.4019% in replay. Query commands still account for 61.6352% and 62.2147% of measured child CPU. These are protocol-group measurements at 0.01-second tick resolution, not function-PC samples or a replicated statistical estimate. Zero-tick requests are not free. Overlapping parent timing components must not be added, and recorded observer overhead is not a complete counterfactual estimate.

The unchanged 12,701-byte CPU reader completed in 11.392793398990761 seconds, checking all 183,384 frame packets/classes, 306,853 events, PID/starttime/parent identities, and 1,282 complete raw Owner hashes and word-8 bounds. All capture and replay request/response containers equal the entire retained original fifth-batch containers. The per-eight-case comparison also preserves frame counts and word-8 ranges.

## Exact records and offline verification

Five transport parts form one strict zlib stream containing **109 exact UTF-8 metadata/control files**, 16868125 original bytes. Original JSON, including nanosecond integers, was preserved as whole UTF-8 strings. The archive contains full numerical/CPU reports, observations, differences, selected inputs, all 17 operator originals, all 38 frozen controls, and complete prefix/preparation/analysis records.

Run `python3 -I -S -B VERIFY.py` to verify the embedded 109 files, their complete control inverses, and cross-record bindings without accessing old host paths. The original archive producer and independent reader completed with exit 0 in 0.8676517860149033 and 0.23493176701595075 seconds, respectively, under separate 600-second / 4-GiB POSIX limits. These archive limits are distinct from the actual native cgroup.

The **188258732-byte EVENTS.jsonl**, original raw wire containers and Owner payloads remain at exact pinned host paths. They were fully read and hashed by the original CPU analyzer but are not embedded in this metadata archive. The offline reader explicitly does not rehash those large external files. The full original3043 result remains **TIMEOUT with 512 partial matches**; matching full3043 remains unstarted. This completed 128-case diagnostic does not grant full3043 qualification.
