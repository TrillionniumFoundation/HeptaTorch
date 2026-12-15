# Independent exact-source streamed-record review

Subject: commit f2dec02a73dd5c9d00f3eda3c33b09a230d31e56, tests/unified_owned_sgd_v1/stream_store.py (8550 bytes, SHA256 b8480f442020e00f0a8ac00119b42a685f8182b30daf3bfc5b79e7f85f28a5d9).

Two complete isolated local control executions against the exact published class bodies reproduced:
1. The streamed observations reader accepts both array and object trailing commas that the original json.loads rejects.
2. A DiskList with logical count one but two physical rows compares equal to an ordinary one-element list. Fully iterating the same spool correctly rejects the row count. The zip comparison does not guarantee complete iterator exhaustion.

The recheck changes only the independent harness output directory; its complete inverse is included. Its actual exec tool result is retained verbatim as structured fields. The first actual report is retained separately. These are parser/list adapter controls only; no native runtime, Torch, training matrix or production file was executed or edited.

Source review also checked the original captured.py, support/native.py, record_io.py, replay_record.py and schedule_native.py at the same fixed commit. The census replacement targets one bare inputs.bind(path) expression whose returned bytes are unused; all census conditions remain present. The 768 MiB limit applies to the Python observer, while original native LimitedSession still passes its independent 64 MiB limit and original ten-second read budget. Existing EOF, complete Owner/event consumption and eight-table reclamation predicates remain intact. These positive observations do not qualify the new adapter until its two defects are repaired and the full original matrix and replay pass.
