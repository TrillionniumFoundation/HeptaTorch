# Actual sparse Git transfer failure

Job `1a289d61c07-774e-5bf6` returned exit 1. The first ten Git steps returned exit 0, including the immutable commit and all 3,432 validation entries plus the root tree. The sparse checkout returned exit 128 before its 900-second deadline: the HTTP connection reset and Git rejected the incomplete pack. This is not a failed fixed-commit fetch or a completed validation deployment.

The original complete report, authoritative terminal, full outer streams, and complete failing Git stderr are preserved here. Every per-process request, terminal and raw stream remains at `/tmp/heptatorch-final3485-validation-git-c10d-v3/data-v1/processes`; the full capture here does not claim that all those separate files have already been copied into Git.
