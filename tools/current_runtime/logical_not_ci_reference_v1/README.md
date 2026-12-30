# Independent Linux reference environment: executable CI route

Run `RUN_REFERENCE_ENVIRONMENT_PIPELINE.py` from the fixed checkout. It performs five real stages in order: recover the complete original source bank, replay all 975 source namespaces and controls, build a fresh official CPython prefix and execute the original prefix observer, derive the complete fixed11 installer, and execute that installer through the stdin-preserving CI driver. It stops on the first real failure. It does not execute Torch numerical cases or native cases.

## Checkout layout

Install the seven files in `controls` from CI_INSTALL_MANIFEST.json into one ordinary directory in the checkout, preserving their filenames. Install the 29 files in `checkpoint` into a separate checkpoint subdirectory, preserving every relative name. Also install the complete original ledger as `checkpoint/DELIVERY_LEDGER.offline-recovery-v1.json` (Git `458e91796e1941c7cf6cfdaa35204aa7d092e53f`, 11,294 bytes); the restorer consumes this ledger as a separate fixed metadata input. The six original environment inputs are already ordinary committed files under their exact main-branch paths; the pipeline checks all six complete bytes against their original pins and `git cat-file` before starting. The original 92 reference inputs remain in `tools/current_runtime/r54_logical_not_comparison_route_v1`; the restorer validates and copies them without rewriting their original cases.

The proposed layout is:

- `tools/current_runtime/logical_not_ci_reference_v1/`: the seven controls.
- `tools/current_runtime/logical_not_ci_reference_v1/checkpoint/`: the complete 29-file checkpoint.

The root agent may choose another directory inside the checkout and pass its actual path. All controls must be committed in the exact requested head. The pipeline rejects modified working files.

## Actual command

Use the repository's already pinned checkout action, then execute this command as the ordinary GitHub runner user. The output parent must already exist, while the output directory itself must not exist.

```bash
python3 -I -S -B "$GITHUB_WORKSPACE/tools/current_runtime/logical_not_ci_reference_v1/RUN_REFERENCE_ENVIRONMENT_PIPELINE.py" \
  --repo "$GITHUB_WORKSPACE" \
  --head "$GITHUB_SHA" \
  --controls "$GITHUB_WORKSPACE/tools/current_runtime/logical_not_ci_reference_v1" \
  --checkpoint "$GITHUB_WORKSPACE/tools/current_runtime/logical_not_ci_reference_v1/checkpoint" \
  --output "$RUNNER_TEMP/heptatorch-reference-environment-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" \
  --run-id "$GITHUB_RUN_ID" \
  --attempt "$GITHUB_RUN_ATTEMPT"
```

The route uses `sudo -n systemd-run` only to create explicitly named services owned by the original runner user. Every service uses `KillMode=control-group`, `Nice=19`, and no CPUQuota property. The two computational services observe the actual memory/cgroup/service limits and all ancestor CPU limits. A 30-minute workflow timeout is sufficient for the declared sequential service maxima; it does not increase any service's execution bound.

## Real prefix construction

Official source:

- URL: https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz
- Length: 20,839,652 bytes.
- SHA-256: `b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c`.
- Published checksum: https://www.python.org/downloads/release/python-31216/
- Published length: https://www.python.org/ftp/python/3.12.16/

The source builder retains the exact archive, checks its complete XZ extent and checksum, validates the entire tar member census before extraction, and builds in a separate directory. It never changes or cleans an existing interpreter. It runs the original configure script with a fresh prefix, original ensurepip installation, test modules disabled, no installed static libpython, and `CFLAGS=-O2 -g0`; it does not use PGO or LTO. All original source files and the exact archive are read again after the build.

The new prefix has to pass the actual unmodified observer: CPython 3.12.16 on Linux x86_64; `sys.prefix == sys.base_prefix`; exactly one pip distribution; all original 37 standard-library imports; complete bounded prefix census before and after. No system or setup-python prefix is presumed eligible. The Ubuntu runner must actually provide a C compiler, make, and the headers needed for those 37 modules. Missing build dependencies cause a preserved failure; the script does not modify system packages.

## Bounds and original predicates

The three pure stages retain 15 CPU seconds, 30-second alarm, 35-second service bound, and 256 MiB. The new official-source build has a separately declared 600-second alarm and per-process CPU ceiling, 610-second service bound, and 4 GiB aggregate memory. Configure/build/install/observer waits are bounded by 90/360/120/30 seconds within that aggregate alarm.

The original fixed11 installer retains 300 CPU seconds, 600-second alarm, 610-second service bound, and 4 GiB. It retains all original fixed URLs and archive hashes, 12,567 immutable Torch members / 751,277,549 bytes, all 11 RECORD checks, original install modes, and all 37 stdlib imports. The new observed Python and pip version are explicit identities. The actual request is passed as a read-only file descriptor; the driver checks its full content before and after execution and verifies complete consumption.

## Actual outputs and failure handling

Each stage has its complete source/argv/resource/output report. The prefix build retains all four process stdout/stderr files and process records, the original archive, full compressed source-member census, and original prefix-observer proofs. The environment stage retains the full controller/request replay, genuine complete child streams, fresh pip report, all process records, and the full environment proof. The driver checks the entire proof stream's Adler32, EOF, decoded SHA-256 and UTF-8 without reserializing its JSON numbers.

A successful pipeline ends with `PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY`. The complete original 731+244 collections and the native comparison remain mandatory next executions. No H execution result, source-VM result, old reference result, or previous native qualification is inherited.

This is newly frozen executable source. Local Python AST execution and actual CI execution have not been claimed; the pipeline itself compiles every control before any build and records actual outcomes.

## Repository workflow and complete readback

`.github/workflows/current110-reference.yml` executes the five stages on a fresh Linux runner. `READ_REFERENCE_REPORTS.py` preserves the complete report bytes, process streams, compressed proofs and official source archive in its artifact. Its log envelopes include the entire selected reports with SHA-256, gzip CRC validation and original file versions. Missing outputs are listed explicitly. Installed Python/Torch trees and downloaded wheel archives are verified by the actual controllers and represented by their complete proofs; they are not copied to the artifact. The original 29 checkpoint payloads and their separate delivery ledger are ordinary committed files.
