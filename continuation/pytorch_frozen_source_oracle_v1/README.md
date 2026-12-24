# Exact frozen PyTorch CPU source oracle candidate

This is a separate, executable source-build candidate. It addresses the exact
source-identity gap without changing the existing official-wheel oracle or any
HIA acceptance condition. It has not yet acquired the full source checkout,
compiled PyTorch, or imported the result in an actual runner.

## The two existing identities

The complete unchanged `compatibility/upstream-lock.json` fixes PyTorch commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`, whose root Git tree is
`156b7013e253ac50abaa4de8a4d2e6dd7acbbb56`.
The complete unchanged `compatibility/pytorch-oracle-lock.json` records the
existing `2.15.0+cpu` wheel's Git identity as
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
These commits are unequal. Their parent relationship and a small recorded diff
do not establish equivalent numerical or behavioral qualification.

The prior wheel-members anchor was fully reassembled from its six existing
physical parts, yielding all 2,227,036 original bytes and the original three
identities. This audit read the complete member manifest, not the 209,530,490-byte
official wheel. In particular, the old Git version is a fact from its unchanged
oracle lock; a member digest alone is not a new import of that wheel.

The new wheel has the deliberately distinct version
`2.15.0+cpu.frozen31a77fc9`. A successful run must import that wheel from a fresh
private environment and observe the exact frozen `torch.version.git_version`.
It does not replace the version expected by existing numerical collectors.

## Fixed implementation and source evidence

`input.json` fixes 21 complete files, including all six Python files, with
2,761,042 total bytes. The four compatibility files remain original. The twelve
retained upstream build files are complete files obtained at the frozen commit.
`source-evidence.json` contains the complete official commit metadata, complete
root tree, and untruncated third-party and Android subtree metadata.

The hosted review reconstructs their actual Git tree objects and all 36 direct
Gitlinks: 35 under third_party and one under Android. Actual execution must then
acquire and verify every recursive submodule, not just these direct declarations.
Every repository's whole commit object, root tree and every tracked file is
recomputed; the eight upstream locked subtree populations and four original
inventory blobs are also checked.

The frozen build uses `scikit_build_core.build`, with upstream requiring
`scikit-build-core>=1.0`. It is not an assumed legacy setup.py invocation.
The exact full build instructions, configuration, dependency metadata and version
generator used to select this entry are retained under `upstream/`.

Read-only repository discovery examined the project root/Makefile, complete
GitHub workflow tree, top-level tools and continuation listings, and the existing
upstream-source transport listing. No usable exact-commit CPU source-build entry
was found in those examined locations. This is not an exhaustive absence claim
about every repository artifact.

## One new workflow

Workflow: `.github/workflows/hia-pytorch-frozen-source-cpu.yml`

It has one Ubuntu 24.04 job, `frozen-pytorch-cpu-source`, with read-only repository
permissions. Its push paths are only this new namespace and this new workflow.
It neither cancels other runs nor changes an existing workflow.

The seven steps are:

1. Check out the exact 21 inputs, input JSON and workflow.
2. Create this actual run/attempt's fresh transport directory.
3. Whole-read and check all input identities, then run real CPython 3.12 AST
   parsing and compilation on every Python file. Check every workflow shell
   body with bash -n.
4. Supervise exact source acquisition, CPU wheel construction, fresh offline
   installation, and a real isolated identity import.
5. Independently read all stopped outputs and original process evidence.
6. Emit complete-or-index records under one shared 2 MiB custom-output budget.
7. Always retain original artifacts, including failed-process output.

The actual checkout HEAD, repository, branch, job, run and attempt are checked.
The output scope is exactly
`RUNNER_TEMP/heptatorch-frozen-pytorch-cpu-RUN_ID-RUN_ATTEMPT`; the transport
directory is its sibling with `-transport` appended. The producer preserves the
actual HOME and uses new private cache directories. It does not copy credentials
or arbitrary workflow environment variables into the build processes.

The driver commands are `workflow.py run`, `workflow.py read`, and
`workflow.py emit`, each receiving the actual repository, fixed input path,
input SHA256 and output scope. The workflow supplies the complete argument
vectors. Its current input SHA256 is
`ef10756da1f0c3ba96d65c15b2a94ffc931d65e60ce7a9d12e8b0c9936593dc0`.

## Source, dependency and build sequence

The source fetch requests the exact 40-character commit, uses no tags, and checks
out a detached HEAD. Recursive Git submodules are materialized at their parent
Gitlink commits. Complete physical bytes, executable modes, symlink bytes,
recursive commit/tree objects, and file populations are verified. A full
canonical-source tar.gz is written and independently read by member before
compilation. The same entire source identities must remain after compilation.

Direct Python/build dependency versions are explicitly fixed in
`build-requirements.txt`. They include the frozen upstream CI build, backend,
CMake, Ninja and MKL versions. NumPy 2.3.5 is retained from the existing project
reference requirement. Other explicitly chosen direct versions are recorded in
the same complete file.

Dependency acquisition is one binary-wheel download attempt with pip retries
disabled. The producer reads every downloaded wheel, checks all members through
the ZIP CRC reader, and records full distribution metadata and whole identities.
It then writes a hash-locked complete requirements file **before** offline build
installation. The fresh runtime environment receives a separate conservative
name closure over those same acquired wheels, with normal pip requirement
semantics and pip check retained. It includes intel-openmp so that the independent
installation is not silently dependent on the build environment's runtime DLLs.

Transitive versions and wheel bytes are resolved during that acquisition, not
prequalified here. They become fixed before installation/build in that run.
There is no claim of pre-pinned transitives, hermetic compilation or bit-identical
binaries across runs.

The build command is:

```text
BUILD_ENV/bin/python -I -m build --wheel --no-isolation --outdir SCOPE/wheels SCOPE/work/source
```

CUDA, ROCm, XPU and MPS are disabled, while Python, MKLDNN, OpenMP and MKL are
enabled. The job uses Release, static MKL, Ninja, GCC/G++, and two build jobs.
The complete actual CMake cache, build environment, tool binaries and version
outputs are retained. CMake FetchContent is configured as disconnected; this is
not a general network sandbox for arbitrary backend/compiler code.

A fresh second virtual environment installs only the already acquired runtime
wheels and the exact newly built wheel using offline hash requirements. Torch is
imported outside the source checkout. Its Python package, compiled extension,
version file and all imported Torch modules must originate inside that installed
environment. The exact Git version, distinct package version, CPU configuration,
child PID, request and wheel identity are all bound to the same job.

## Stopped readback and failures

The read mode launches no compiler or Torch process. It rechecks complete original
process receipts, all stdout/stderr files, fixed inputs, original physical file
fields, the entire canonical source archive, complete built wheel and member
payloads, and the installed wheel payload. The installed RECORD is the one
explicit installer rewrite; all other original wheel members remain byte-equal.
The audited package-root layout rejects unexpected wheel .data relocation.

Failed acquisition, build, installation and import stages retain their original
error, streams and receipts. A successful stopped read of failed evidence is
labelled retention-only and does not qualify a build. If failure occurs before
a producer report can be written, the parent/preflight files and always-artifact
step remain the evidence boundary.

Every retained console role receives a complete payload, a whole-file identity
index, or an explicit missing record. Partial JSON is never emitted as a whole
original. Full source archives, wheels and streams remain in the artifact even
when the console can only index them. Four direct driver-output cat commands
were removed following peer review so these same files are not printed outside
the shared emitter budget. Actions service messages and shell scaffolding are
not represented as emitter payload.

## Budgets and limits

The new job has a 360-minute cap. The source-build parent is capped at 300 minutes;
CPU compilation at 180 minutes; pure stopped readback at 20 minutes. Source
acquisition, complete source passes, dependency setup, installation and identity
have separately fixed limits in the input and execution contract. All stages
check their deadlines before advancing and before granting success. Processes
have bounded streams and are waited after termination.

The explicit non-checkout step maxima sum to 354 minutes. Checkout has no separate
step cap, so checkout and Actions overhead use the remaining job time and any
unused phase time. This is a budget boundary, not a prediction that every maximum
can run to completion. No existing job, fixture population or timeout was changed.

The producer checks at least 8 GiB host memory, 12 GiB free space before source
acquisition and 8 GiB before compilation. These are admission minima, not a claim
that the actual build will fit. Complete source, archive, file, report and stream
bounds are listed in `execution-contract.json`.

## Review and authority

`review_entry.js` exposes `runFrozenSourceOracleReviewEntry(IO,H)`. It explicitly
reassembles all six prior wheel-anchor parts within each invocation, reads every
fixed input and the workflow, reconstructs tree identities, and compares the
entire replayed finding byte-for-byte with the sealed finding. It does not depend
on a prior agent-local whole-file cache.

The completed hosted review has 187 checks, 30 logical whole reads totalling
5,023,499 bytes, including 29 physical inputs totalling 2,796,463 bytes and the
separately reassembled logical wheel anchor. Hosted Python checks cover lexical
string/delimiter balance only; actual CPython compilation is an explicit first
workflow gate.

The independent limited peer binds the final three programs, input, workflow,
twelve original upstream files and console-budget correction. Neither review
executed CPython, source acquisition, compilation or Torch.

Even after a future successful run, this entry qualifies only the exact-source
CPU build and installed identity. Numerical oracle populations, native HIA
behavior, and full PyTorch acceptance require their own subsequent explicit
integration and actual results. They remain false throughout this candidate.

Root is the sole branch/ref writer and performs the fresh publication check.
This package contains immutable candidate blobs only.
