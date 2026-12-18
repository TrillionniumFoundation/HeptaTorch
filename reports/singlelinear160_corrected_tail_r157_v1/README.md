# Corrected160 original archive suffix: complete data readback

The assigned suffix is parts 175 through 349 of the original completed archive. All 175 successful complete tool responses and 19 failed-read responses are retained, including every request offset and immutable file version. Each response was written locally and stored in Git with a complete readback. The original 19 failures are not rewritten as successful attempts.

The independent frozen Python data reader actually returned exit 0 (c15c86). It checked every original response, all 175 chunk SHA-256 values, exact 64 KiB ranges and the final 43,992-byte EOF fragment, the complete 194-record local census, and unchanged inputs after reading. It reconstructed the exact 11,447,256-byte suffix at offsets 11,468,800 through 22,916,056 and physically read it back. Its SHA-256 is 30b01b0cea27371b2556f093ac83935806677c7879ac1ca6d026ce67e8e50d24.

The complete original suffix transport index remains index.json (Git 8141360a294647556307ad001dc6ac3cbefa8ed8). The full 92,593-byte independent report is actual/report.json; request and actual execution records are alongside it. The original reader code is preserved. A short 2.5-second interval was added only between consecutive ordinary read calls; its separate orchestration source is retained.

This suffix cannot independently verify the whole gzip stream or tar. Full-archive reconstruction, gzip CRC/EOF, tar members and numerical/runtime result interpretation remain the responsibility of the whole-archive consumer after joining the separately owned head. No native, Torch, runtime observer or original archive-copy job was executed by this task. Global/default qualification is unchanged.
