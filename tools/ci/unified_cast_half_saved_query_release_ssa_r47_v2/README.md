# Half saved-query, view-release and SSA source CI v2

This immutable package uses the published canonical-copy reader correction in CI16 v2. The CI17 coordinator is byte-identical to v1. Its original sixteen source commands and the added query/release/SSA source command are unchanged, including all populations, original 64-unit/14-limit checks, original 2047-SSA capacity check, and all model and inverse verification.

The original GitHub run 52177657811 remains failed. CI16's source command succeeded there; the coordinator compared a canonically serialized spec with the original JSON key order. The single reader correction and full original failure records were published in commit 0ff9721935364c878988d23e588cc7bd1562a4d7. This pipeline freezes that corrected parent package and records its complete program, inputs, workflow, manifest and lock. It does not relabel the earlier job or transfer its qualification.

All earlier v1 packages and workflows are retained. The v2 workflow performs a fresh seventeen-stage GitHub execution and preserves complete output on success or failure. Its stage budget sum remains 3360 seconds; the job ceiling remains 60 minutes. The added source command retains its 180-second, 2-GiB cgroup limit. No compiler, linker, native image or Torch executes in this source workflow.

The expected source result is the original 0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770 content projection. Later combined 41fa changes have their own source records and native evidence; they are not silently admitted by this seventeen-stage workflow.
