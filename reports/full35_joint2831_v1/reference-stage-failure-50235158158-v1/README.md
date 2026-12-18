# Actual joint run 50235158158: first F64 reference-stage failure

The unique workflow run 50235158158, job 154934296878, completed with failure.
Its complete 79,979-byte official job log is retained unchanged. The complete
original 33 source gates, public192 context, fresh fixed reference environment,
and both independent reference snapshots passed in this actual attempt.

The first failed outer stage was `06-original-F64-under-fixed-V5-ancestor`.
The first failed inner stage was `strict-two-control-reference`, which invoked
the original 2,819-byte `tests/f64_half_controls/run.py`. The visible job log
contains the unchanged supervisor's nonzero-stage assertion. At this checkpoint,
the strict child's original stderr and its complete report have not yet been
read. The root cause remains unknown.

The monitor reported zero complete entry frames and zero hardware write events.
Its aggregate `OPEN_OR_OBSERVED_FAMILY_VIOLATION` label does not establish a
family-word violation in this attempt. Neither the full F64 population nor the
original 35 groups is qualified by these observations.

GitHub successfully retained the complete original archive as artifact
17200865572: 3,555,682,195 bytes, SHA-256
`d474aaeeb96413c8c4f0b83eb78ba96dfb0daa97c7ba00119ce77889d1b06815`.
The official artifact metadata was independently read after the shared API quota
naturally reset. The archive is unexpired. The dedicated artifact download tool
returned `UNKNOWN` without a reusable file reference; its exact response is kept.

A single read-only desktop diagnostic was then launched as job
`1a287d6fd96-774e-47d3`, stable key
`heptatorch-joint50235158158-original-f64-artifact-diagnostic-c10d-v1`, request
digest `e3e0d2a5289163a9f48ecdab26b6f1f6a116ffac9510533f7f957dcdf5a52efe`.
It uses the normally configured `gh` executable to download this exact original
artifact, retains the ZIP, checks its whole SHA, reads all 54,524 original inner
members against the complete fixed manifest, and selects the root/F64 reports,
the original strict-control streams, and the original control source. It does
not execute any original source, HIA application, Torch workload, or numerical
fixture. Its overall budget is 900 seconds, one CPU, 1 GiB memory, and a 20 GiB
disk floor plus 1 GiB reserve. This checkpoint records the launched state only.

The new reader's source checks used a clearly synthetic four-file TAR. One
positive read and four rejection checks passed: changed full member bytes,
changed mode, missing manifest member, and incorrect full inner compressed SHA.
These controls do not constitute a read of the actual failed-run archive.

All original production budgets, source gates, numerical predicates, case
populations, and original workflow identities are unchanged. No replacement
joint run or numerical retry was launched by this diagnostic work.
