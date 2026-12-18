# Portable 3478 source-derived double cold

This controller runs a new, independent `SOURCE_DERIVED_FRESH_COLD_3478` profile. It preserves the original 3478 builder and the recursive historical 2962 physical-parent binding as separate, unchanged subjects. The new controller never calls that historical physical gate or claims its result for a different directory.

## Fixed inputs and scope

The controller lock is `9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76`. It pins 24 complete files; including that lock, each execution reads and independently copies exactly 25 physical files. The source package lock is `f977c4066b11736354742a0cc1d2c8b91f4db19f6ec45a240250f073705a4ed5`; the cold consumer lock is `939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f`.

The source capsule contains 77 complete fixed sources, including all 33 original direct-input roles and retained compiler/linker bootstrap binaries. Full original parser, signatures, SSA, arity, call graph and ancestor byte inverses are recomputed in a new physical source admission. Historical source and physical receipts do not supply new qualification.

Each new cold build preserves the original 30 dense units, all 31 compile/link processes, all original requests/streams/EOF, full source and Owner checks, all 96 native artifacts, and the additional complete native manifest/build receipt. The unchanged original pair reader compares all 96 actual artifact bytes and rejects shared artifact inodes. Both complete cold bindings are repeated after the comparison.

A successful result qualifies only these two fresh cold builds. It does not qualify runtime execution, the original 876, full 35, F64, or any Torch numerical comparison.

## Exact stages and limits

| Stage | Outer seconds |
| --- | ---: |
| New source materialization | 1200 |
| Cold A | 7200 |
| Complete binding A | 1200 |
| Cold B | 7200 |
| Complete binding B | 1200 |
| Complete pair and repeated bindings | 1800 |

Within each cold, the original compose/partition/native deadlines remain 1200/1200/1800 seconds; each original compiler/linker command retains 120 seconds. The initial filesystem admission is 21 GiB, comprising the unchanged 20 GiB floor plus 1 GiB work reserve. The running floor remains 20 GiB.

The new outer controller restricts itself and descendants to one available CPU and a 4 GiB address-space limit. This is explicitly an RLIMIT_AS policy, not a claim about cgroup aggregate RSS. It rejects a stricter existing host address-space limit rather than widening it.

Every stage retains its explicit argv, cwd, deadline, actual exit and both raw streams. A deadline first requests SIGKILL for its process group and waits at most 15 additional seconds. If communication remains incomplete, both exception prefixes are preserved independently, actual signal/exit observations are retained, and EOF stays false. No unknown terminal is converted to success.

## Selected execution channel

The reviewed workflow is `.github/workflows/hia-portable3478-double-cold.yml`. It responds only to one separate commit that adds `tools/ci/portable_training3478_cold_v1/execute-v1.json`. The source publication does not include this marker.

The marker commit must change exactly that one path. The job rejects a repeated run attempt before creating any cold build. Its fixed Ubuntu 24.04 / Python 3.12.16 job has a 360-minute cap; the double-cold step has 330 minutes, and complete preservation has 15 minutes. No desktop execution runs in parallel.

The hosted attempt root is:
```
$RUNNER_TEMP/portable3478-double-cold-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT
```

The new source admission, cold-a, cold-b and bindings all live beneath its `attempt/` directory. Complete or partial originals are always packaged with the unchanged original `tools/ci/package_evidence_v1.py`. A raw partial-originals artifact is retained if packaging fails.

The only optional disk cleanup is restricted to a disposable GitHub-hosted runner and its preinstalled SDK directories. The required 21 GiB admission is checked afterward; no threshold is reduced.

## Reusable deployment capsule

The complete actual deployment capsule is 9,698,106 bytes with SHA256 `1ec1e899e9e5f41e56d25ecde395463d223cbc4f0930022bc491b8f08e46cc7d`. Its complete 25-file population, embedded lock, all modes, gzip CRC/exact EOF, and canonical TAR population were checked. A new directory restoration also passed with independent inodes for every file. These are source-only results.

Prepare or restore through `deployment.py`; restoration does not execute a build unless `--execute` is explicitly supplied. The desktop route is retained for later use but is not selected for this first attempt. It must use a separate fresh root and cannot overlap a hosted attempt. No old 44e1/478c directory is used.

## Actual source controls

The final controller/deployment controls passed 8 positive checks and 35 rejection checks. They include four real ordinary Python test children, one real spawn failure, and three explicitly injected post-kill communication failures. They run no HIA compiler, application image or Torch.

The workflow source controls passed the exact valid marker and rejected 10 invalid cases, including a repeated attempt, unrelated commit changes, wrong lock, duplicate keys, scalar-type substitution and an existing output root. Five Bash syntax checks and all three embedded Python blocks passed; no workflow script, Git command or build was executed by these controls.

Earlier capsule/preflight versions and the original cleanup gap are retained with their own source identities. Their results are not relabeled as final-code executions.

At source publication time, fresh cold execution remains pending. Only an observed successful workflow result can change that status.
