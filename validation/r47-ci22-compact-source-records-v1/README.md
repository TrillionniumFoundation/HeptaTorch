# CI22 original source-stage records
This package preserves the original CI run 52232664073, attempt 1, commit f19addfe43ace45e3976042b322e73c6f1841843.
The original 22 stages completed successfully. They are source-only stages: no compiler, linker, native or Torch execution is transferred from this run.
The compact archive contains the complete original FINAL_REPORT, both requested ARTIFACT_INDEX files, the four CI21 coordinator records, every sibling of all 22 receipt directories, all stage controls and referenced reports/handoffs/source indexes, and the final real344 reports/index. Every JSON member is stored as its original UTF-8 string; nanosecond integers are never reconstructed.
The collector hashed the complete original 352,529,642-byte ZIP and streamed each of the three final packed proofs through zlib, checking its full compressed bytes, decoded bytes, SHA256, CRC and single-stream termination. The large proof payloads and unselected members remain in the fixed original ZIP; they are not uploaded in this compact package.
Run the portable default record reader:
    python3 -I -S -B VERIFY_RECORDS.py
To independently re-read the full original ZIP and the three proofs as well:
    python3 -I -S -B VERIFY_RECORDS.py --zip /absolute/path/ARTIFACT.zip
The default reader verifies all archived raw members and their source-stage identities, command/environment/cgroup observations and original budgets. It does not reexecute source predicates, compiler or native tests. The optional ZIP check additionally reads the original archive/proofs.
