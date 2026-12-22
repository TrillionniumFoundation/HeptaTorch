# Frozen Joint3892 scientific replay

This directory publishes the complete frozen scientific records for the ABS, SOFTPLUS and LOGSIGMOID joint native candidate, including ten parent histories and the unchanged comparison policies. It contains 96,765 logical scientific files totaling 2,237,663,503 bytes in a SHA-deduplicated, self-contained compressed archive. The archive also records current export identities separately from the original historical identities.

## Run

Use Python 3.12 or later with several gigabytes of free disk space and an empty output location:

```sh
python3 -I -S -B tools/current_runtime/abs_softplus_logsigmoid_joint_v1/run.py --output /absolute/new/joint3892-replay
```

The entry verifies every publication file against EXECUTION_INPUTS.json, restores and checks all scientific bytes and modes, and runs the exact frozen 20-file replay sources. It replays 3,892 final numerical cases across 3,893 sessions and 437,266 frames. Eleven separate mode controls contribute three sessions and 122 frames. The ten parent histories contain 4,114 additional historical case instances and are not counted again as final coverage. Original failed comparisons and their differences are retained.

The independently derived portable product reader checks the complete 266-input closure, 31 compilation units, 32 recorded cold compiler/linker processes, 37 cold inputs and 66 complete products. It verifies the runtime, manifest, native image, original 14 limits, full source and unit inverses, 17 changed functions, one added function, 3,829 unchanged existing functions and five whole-function moves. The fixed final image is aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f.

This public entry performs saved-record verification. It does not execute the native image, Torch, a compiler or a linker, and it does not capture new references. Recovery provenance is preserved separately from the frozen historical records; rebuilt byte-identical images have current physical identities.

The final source has 32,707 external calls and only 61 calls of headroom. The packet does not close any of the 17 full PyTorch contract gates, does not qualify a full rewrite and does not promote source33, original35 or the default runtime. Operator SDK envelopes are excluded from the scientific packet and retained privately.

## Wrapper metadata correction

The original frozen scientific manifest remains byte-identical. Some handoff-derived metadata was outside its selection; the public packet now binds those additional metadata files explicitly and verifies their exact separation from the scientific manifest. The first public attempt passed scientific restoration, numerical replay and product checks, then failed while reading an absent auxiliary metadata file. Its source, complete scientific stdout/stderr and three successful child reports are preserved under evidence/public-entry-v1 and publication/entry-v1. No numerical policy or product assertion was removed.
