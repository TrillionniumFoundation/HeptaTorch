# Cumulative F64 group and capacity source

This package restores one exact native source tree (60 files) and the separately bound public Python client (14 modules). It includes cumulative F32 refresh, SGD, paired multiplication, F64 selection/group identities, untracked-destination F64 CopyBackward, and equivalent local-reader call routing qualified on image `d7b31489f97ca6d23a9d83c6cd23d134413654f6aa3bf69a0b5ce7df2825e49d`.

The source contains 4,009 functions in 42 units. All 14 limits and all owner positions are preserved. Actual external calls are 30,974, leaving 1,794 positions under the unchanged 32,768 limit. The final transform retargets 1,695 call sites in 186 existing functions to already-present same-unit helpers whose complete bodies equal `getw` after the function-name rename.

## Reproduce

From a checkout containing the committed exact-toolchain archive:

```sh
python3 -I -S -B tools/current_runtime/cumulative_f64_group_capacity_r43_v1/public/run.py --repository "$PWD" --output /absolute/new-output
```

The entry restores complete source/client and the pinned compiler/linker, cold-builds all 42 objects plus the executable, compares every product byte with the qualified build, and executes original group44 + protocol43 + original protocol16. These 103 cases include 94 exact rejected-frame rollback checks and complete ownership/lifetime/raw-wire replay. No historical parent build runs.

Use `build.py` with the same arguments for source/cold only; add `--restore-only` for source recovery. The active public client is output `client`. The historical embedded ACK13 in `candidate/client` remains part of exact source60 and is not the active public14.

Original control programs, populations and assertions remain unchanged. Only the outer source/client/native bindings and archive cardinality change, with complete program/index inverses. Recorded same-image regressions and fresh public103 execution are identified separately. This scope does not claim full PyTorch compatibility, full35 admission, tracked-destination F64 Copy history support or default promotion. Earlier original154 refusal differences remain historical failures and are not relabeled as original passes.
