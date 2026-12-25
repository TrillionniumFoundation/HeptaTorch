# Portable exact-source PyTorch CPU oracle

This is a parameterized consumer of a **successful original canonical CPU artifact**. It adds no stage to the original CPU job and does not change that producer, its input, its workflow, the old official wheel, any HIA program, or the full-acceptance ledger. No successful exact31a artifact is supplied by this package, and no Python, pip, Torch or HIA execution is claimed by its hosted review.

The fixed upstream source is commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457, tree 156b7013e253ac50abaa4de8a4d2e6dd7acbbb56. Its distinct build version is 2.15.0+cpu.frozen31a77fc9. The previously pinned official wheel uses a different commit and cannot replace this source build.

## Required real inputs

The caller supplies four separate pieces of original evidence:

1. An externally authenticated, complete origin JSON and its independently fixed SHA256. origin.schema.json describes the fields. This is a schema, not a successful fixture. The manifest contains the actual producer run, attempt and HEAD, the actual artifact ID/name/archive digest, exact output/transport layout, every complete file descriptor, and the four full report descriptors.
2. The original downloaded artifact ZIP whose entire SHA256 matches that origin.
3. Its complete extracted regular-file tree. Every file must match the fixed origin, with no omitted or additional file. The ZIP is independently streamed, CRC checked, and compared member by member with the same whole identities. No download or extraction is performed by this implementation.
4. A separate real Git checkout at the original producer's GITHUB_SHA. All 22 original program/input witnesses, the original input.json, and the original workflow must exist there with their fixed content and executable modes. Supervised local Git commands read the complete commit and necessary tree objects; complete object hashes and all 24 path mappings are recomputed. Git protocol access is disabled in these child commands. A HEAD string alone does not satisfy this gate.

The consumer's own repository checkout contains the 29 fixed runtime files listed in input.json. It is a separate current source checkout, and its actual HEAD must match its current GITHUB_SHA. Original producer context and new consumer context are never substituted for each other.

Artifact layout is an explicit parameter: the original output and transport directory basenames and sibling relationship must be preserved. The program does not guess the flattening used by an artifact downloader. The original live work directory is not part of this artifact. Historical source and installed-file physical facts remain historical; the program never claims to recreate those original inodes.

## What is verified

admission.py admits only the complete original successful build report and the successful exact-source readback. The latter must have status PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK and exact_source_oracle_qualification=true. A reader that successfully preserves a failed build does not qualify. Both original supervising parents, their exact commands and environments, all process receipts and full streams, shell exit records, complete retained-file roster, fixed producer inputs, original identity request and report remain bound to their original context.

source_content.py independently verifies every recursive source commit, tree, Gitlink and archived source blob, the complete canonicalization preimages and Git stdout, before/after source equality, fixed official source fixtures, complete built-wheel CRC/member identities, every dependency wheel and its members, original direct and runtime locks, complete CPU CMake configuration, and historical installed identity. The actual built wheel filename, size and identities are read from the successful original records. None is guessed.

consume_oracle.py creates a fresh private CPython 3.12 environment with --copies. Pip uses only the retained local wheels and complete frozen locks, with --no-index and --require-hashes. The source wheel is installed with --no-deps. The unchanged original identity probe runs in that new environment and records the real current process, imported files, CPU version and distribution inventory. Every installed Torch wheel payload and the separate pip-written RECORD are read completely. Full source/artifact verification runs before and after installation. A separate read command repeats complete verification without rerunning Torch.

The successful read return keeps these domains separate:

- producer_context: the historical canonical build's ten original GitHub fields;
- consumer_context: the actual current job, run, attempt and HEAD;
- complete_origin and complete_original_export: complete current facts for the unchanged historical evidence;
- producer_checkout: actual complete commit/tree/path verification in the supplied old checkout;
- fresh_installation: the actual new environment, original probe report and complete installed payload facts;
- complete_processes: complete stopped current receipts and streams.

A successful portable read grants exact-source oracle installation identity only. actual_HIA, native_numeric_qualification and full_PyTorch_qualification stay false. It does not run the pow population or any HIA value tests.

## Actual invocation contract

All paths below are supplied by the caller from real evidence. The current job must be named portable-pytorch-source-oracle, run on Linux x86_64 with CPython 3.12, and retain the real GitHub environment. No actual Actions workflow is included in this package.

The output path is exactly:

    RUNNER_TEMP/heptatorch-portable-pytorch-source-GITHUB_RUN_ID-GITHUB_RUN_ATTEMPT

The origin, artifact archive, extracted artifact, producer checkout and current repository are outside this fresh output. The readback target is a fresh file with an existing parent outside all verified directories.

First run the actual Python compile gate with the published input SHA:

    /usr/bin/python3.12 -I -S -B continuation/pytorch_portable_source_oracle_v1/preflight.py \
      --repository CURRENT_REPOSITORY \
      --input CURRENT_REPOSITORY/continuation/pytorch_portable_source_oracle_v1/input.json \
      --input-sha256 PUBLISHED_INPUT_SHA256 \
      --output FRESH_PREFLIGHT_DIRECTORY

Then execute the producer:

    /usr/bin/python3.12 -I -S -B continuation/pytorch_portable_source_oracle_v1/consume_oracle.py run \
      --repository CURRENT_REPOSITORY \
      --input CURRENT_REPOSITORY/continuation/pytorch_portable_source_oracle_v1/input.json \
      --input-sha256 PUBLISHED_INPUT_SHA256 \
      --origin COMPLETE_ORIGIN_JSON \
      --origin-sha256 EXTERNALLY_FIXED_ORIGIN_SHA256 \
      --producer-checkout ORIGINAL_COMMIT_CHECKOUT \
      --artifact-root COMPLETE_EXTRACTED_ARTIFACT \
      --artifact-archive ORIGINAL_DOWNLOADED_ARTIFACT_ZIP \
      --output EXACT_CURRENT_RUN_OUTPUT

After that parent has fully stopped, use the same arguments with mode read and:

    --read-output FRESH_SEPARATE_READBACK_JSON

Both library APIs take the same nine positional arguments, in this order:

    run(repository, input_path, input_sha256, origin_path, origin_sha256,
        producer_checkout, artifact_root, artifact_archive, output)

    read_installation(repository, input_path, input_sha256, origin_path, origin_sha256,
                      producer_checkout, artifact_root, artifact_archive, output)

The original ec9 probe source is imported only as the actual child executable. The old producer library supplies unchanged source/wheel parsing helpers and the ordinary process supervisor. Its context, bind and read_complete functions are never used to impersonate the original job in the new environment.

## Budgets and failure evidence

The new run has a 4,200-second total deadline. Explicit sequential phases are producer-checkout 300, first full export read 1,200, fresh installation 600, original identity probe and installed-file comparison 300, and second full export read 1,200 seconds. Their sum is 3,600 seconds; the remainder covers serialization, final readback and retention. The complete independent read has a 2,400-second deadline, with a 1,200-second complete export section. Child command caps are nested inside these phase caps; they are not additional time.

Original source/wheel limits remain source 32 GiB, canonical source archive 16 GiB, each source file 2 GiB and each wheel 4 GiB. The new downloaded-artifact transport has explicit 64 GiB compressed and 128 GiB expanded bounds. These are finite reader limits, not observations of any actual successful artifact. Complete JSON reports have a fixed 512 MiB bound.

Primary exceptions, original process failures, full receipt/stdout/stderr files and retained failure JSON remain available. Qualification is revoked on any installation or retention failure. read may successfully preserve a failed installation, but its status is PASS_COMPLETE_FAILED_PORTABLE_SOURCE_RETENTION and both oracle qualification flags remain false.

A future workflow must supervise the actual entry processes, retain the complete current output and separate readback, capture failures and give ordinary process cleanup time outside the fixed child deadlines. It must not start on a failed or incomplete canonical producer artifact. No workflow, origin fixture, source acquisition, successful installation, numeric comparison, or qualification transfer is asserted here.
