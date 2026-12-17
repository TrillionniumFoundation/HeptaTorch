# Preserved layout/memory-format object failure

Run 49936880066 at `170e6c87c4a6e6a32c0b054d68966985c3faf255`, job 153914569178, completed with failure. The complete official log is 265,891 bytes and contains 232 unfiltered JSON records, all retained here. The run/jobs/artifacts API responses are retained without rewriting.

The original eleven-export metadata producer and its complete pure reader succeeded first. They report the same 857,056 foreign scalar calls, including 83,704 layout/memory-format metadata calls and 96,400 property calls; the readback is not a second execution. That success does not qualify the Python object layer.

The object driver then entered its complete parent-before gate. The nested scalar pure reader requested the same final-phase reference receipt already written by the earlier metadata pure gate. The unchanged `reference.pure` guard rejected the existing output with `ValueError: fresh pure-reader evidence output`. This happens before the new object compiler/capture loop. No new object result, mismatch index or successful object population is inferred.

All eight relevant executed source files were freshly fetched in full at the actual failed head. Their complete text, Git blob identities, lengths and SHA-256 hashes are retained in `executed-sources.json`. The physical traceback can show the original unmodified source line; the preserved parent adapter performs the exact full-source label substitutions before execution.

Artifact 17066321850, `hia-layout-memory-format-49936880066-1`, has 1513902869 bytes and digest `sha256:7a7e7d7ffb456389c07bb591295dcb92135c532478295a8474521078b23ad7b8`. Its upload and CI archive readback succeeded after the failed computation. The CI transport record reports 46317 members and 4320495808 payload bytes. This review fetched official text APIs/logs and full Git source files; it did not download or open the ZIP and does not present transport as object qualification.

The proposed separate receipt correction preserves all 7,043 reference rows, all 6,773 non-factory object requests per cold, 270 factory rows with zero credit, the entire scalar/shared/layout native and private gates, and all original 120/180-second child budgets. The full new workflow must still execute; the historical failure remains a failure.
