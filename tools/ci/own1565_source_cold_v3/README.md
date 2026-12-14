# Independent own1565 product-v3 SOURCE and cold CI

This finite push workflow runs the corrected dual-closure product revision in a separately identified Ubuntu runner. It has no workflow-dispatch, rerun, SSH, ai395 process, Tensor, Torch, or produced-ELF execution step. ROOT must publish the reviewed workflow before any new CI result exists.

## Product revision and environment derivation are separate

The base checkout is the complete published product v2 at commit 7d8bff7ccf54bf56f21530cde862dc3ebe8f9457. The materializer reads all 261 package files and nine auxiliary files, applies five complete package replacements and three complete auxiliary replacements, and checks every resulting whole-file size, SHA-256, Git blob identity, and source mode. Each replacement retains both complete endpoints and an exact inverse. The original two historical JSON files with mode 0600 are copied as 0600; Git's transport mode does not replace the source mode.

The v3 repair is defined by master 0d643bc4e7199a973eb176c17c66b53cfdaa460a. It fixes the old tensor-root denominator check: the complete tensor closure has 92 defined functions and the command closure has 141, including 49 command-only functions. The 1,312-function delegated closure is also checked in full. Full body identities, call multiplicities, the original two or three external support names, all 18 variants, 36 identity refusals, two positive controls, 18 typed SSA bodies, and the retained 17-parameter parser rejection remain required. The fixed parser limit remains 16. The 5,119,719-byte HIA candidate remains SHA-256 a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661.

Only after this product correction is materialized does derive_environment.py apply one environmental literal edit: the controller's executable SHA binding changes from the original ai395 Python to the actually observed Ubuntu CPython 3.12.3 image. All nine original controller helper functions are retained. The original v3 real-file command form is preserved. The complete controller ancestry inverse includes the single environment edit. The derived payload changes only the controller and its derivation; the configuration changes only the payload's bytes/SHA/Git pins. The command changes the executable, its configuration-digest argument, and stdin. No product HIA or package source is modified by the environment derivation.

The derivation has a deterministic content-and-mode manifest. Its full expected JSON is included and the Python generator must reproduce it byte for byte before SOURCE begins. The current runner's inode and timestamp identities are captured separately and rechecked after the stage. This does not reuse historical inodes.

## Actual evidence reused

The original successful witness was run 49317312621 on commit 1feedc6ff713694c5da8d633010cff816b3a6c61. Its complete artifact 16767308444 has ZIP size 469,824 bytes and SHA-256 9289b8bf0640d06fc95b9f0f3cff46c609376ea1999e00adb43dfbfba12573b9. All 23 members, totaling 2,074,596 uncompressed bytes, were independently read and verified. ROOT closure 3512f4715bf29726f86c115c5d61665378f5c34f records that verification.

The ZIP is a frozen base64 file in this repository. No artifact download, expired URL, or new bootstrap run is needed. The installer verifies every member header, CRC, whole content identity and complete census. It recreates only the exact compiler and linker as executable inputs, with mode 0700 matching the original measured tools; their ZIP member copies have mode 0500 and that transport distinction is retained.

The new runner must independently reproduce the complete observed Python/stdlib/host-tool compatibility digest fbed6019f024f06eabbc901cf70fd3da4a5898acd40c54fc43d1b9ea446d2dca. The original compiler and linker byte identities remain fixed. The original bootstrap, Hepta and legacy source repositories are checked out at their recorded commits for fresh source identity evidence. Their compiler bootstrap scripts are not rerun.

The original witness measured about 90.8 GB of available disk. That measurement does not predict the new runner. Actual statvfs must show at least 17,179,869,184 free bytes before installation, before SOURCE, and immediately before cold compilation. A runner image update, missing dependency, identity change, insufficient space, or unsupported systemd/cgroup configuration produces a failure artifact instead of relaxing the binding.

## Execution and limits

The new workflow watches only its own workflow file and this new adapter directory on branch pushes. Tags are excluded by the explicit branches filter. It does not match the old witness workflow's path filter. Concurrency does not cancel an in-progress run; GitHub may replace a pending run.

The SOURCE child is a separately identified systemd transient service with 600 seconds, CPUQuota 100%, a 100 ms CPU period, MemoryMax 4 GiB, and no swap. The cold child retains 3,600 seconds, CPUQuota 100%, MemoryMax 16 GiB and no swap. Each original compiler/linker invocation retains 120 seconds. MemoryMax is a cap, not a claim that RAM has been reserved. The runner records actual memory and cgroup properties.

The original portable builder must produce all 30 fresh objects and one linker result. The verifier checks all 31 child terminal states, complete stdout/stderr EOF, every source/object byte identity, the complete link packet, fixed stack limits, and the unexecuted ELF identity. No old object or old ELF qualification is reused.

The outer CI helpers have separate bounded execution times: 300 seconds each for artifact installation, product materialization and derivation, and 6,300 seconds for the stage adapter, which includes its fresh environment checks and both independently bounded children. The workflow has a finite 150-minute outer budget to include checkout, evidence verification, and artifact upload. These outer limits do not extend either product child's limits. A timeout, OOM, incomplete child terminal, or missing EOF stays FAIL_OR_UNCONFIRMED.

## Files and evidence

ci_pipeline.py verifies stage-lock.json and the complete finite adapter census before running helper files. It creates fresh output directories and never retries a job. The stage runner installs the original absolute input layout in a new private directory on the CI runner and bind-mounts only that private directory at the expected alias. It refuses an existing alias. It does not modify a remote host.

Every helper's first PID/argv, terminal result, both complete streams, failures, current source identities, SOURCE output and full cold output remain in the artifact. The final artifact is uploaded even when a stage fails. SOURCE success and cold success require their own full verification reports; a GitHub launcher exit code alone is insufficient.

The result may claim independent CI SOURCE/cold validation only after those new children and physical outputs actually pass. It does not claim upstream equivalence, a numerical tensor result, ai395 qualification, or a native execution of the produced ELF. At draft time all new SOURCE, cold, and native results are null.

## Static preparation boundary

The complete v3 static reproducer and all closure membership/body/call checks ran in V8 and reproduced the frozen result exactly. The offline CI derivation predictor generated all derived bytes and complete inverses using the already observed environment, including the expected derivation SHA. Python AST and these new CI modules have not executed in the current unavailable local executor. Their isolated Python startup, complete input checks, and expected full-byte comparison are mandatory in the new CI attempt. No unavailable local check is reported as passed.
