# Generator131 source and tool integration, R43

This package publishes the verified Generator131 source changes and eleven complete original JSON reports for native image `f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31`. The actual original 131 cases passed, and the original raw-traffic reader independently replayed the same execution. This is a qualified component; the full35 suite and the default public runtime remain separate open work.

## Actual result

The original four groups passed: 24 oracle cases, 11 native cases, 59 entry cases and 37 dispatcher cases. The same-image audit covers 37 persistent children, 4,035 frames, 71 entry/probe processes and 31 dispatcher/probe processes. The image contains 3,950 HIA functions in 42 units and came from 42 actual compilation processes plus one actual link. The three separate Generator tools were built with six actual processes. The Image16 linker additionally passed two independent cold builds comprising eight actual processes.

The probe originally overflowed the existing relocation budget: the application used 32,764 slots and the old probe required eight more. The change copies the complete existing 758-byte `getr` function into the probe, reducing the probe's external relocations to four. All original probe instructions remain, and the combined count is exactly 32,768. All fourteen limits and all 42 application objects remain unchanged. The original overflow failure is retained in the operator capsule.

## Published files and source composition

The producer payload contains 65 complete UTF-8 files totaling 3,627,633 bytes before the four publication files in this directory. The 22-file source-change handoff includes complete before/after source files, new helpers and reversible overlay records. Stage metadata accompanies those files under `sources/`.

Apply the complete `sources/overlay-v2/OVERLAY.json` transformation to its pinned source basis first, then `sources/probe-v1/OVERLAY.json`. Their before/after files and added helpers are preserved exactly. The final fixture file is `sources/probe-v1/after/tests/current_runtime_generator_fixtures.py`. These overlays target their recorded source basis; do not replace an unrelated live checkout without comparing the recorded complete inputs.

The immutable source-only handoffs predate the native run and still say that native qualification is pending. They are preserved as historical inputs. `GENERATOR131_HANDOFF.json`, `ROOT_QUALIFICATION.json` and the complete final reports record the subsequently completed execution.

## Restore all eleven complete reports

Run from the repository root with fresh output locations:

```sh
python3 -I -S -B tools/current_runtime/generator131_source_tools_joint_r43_v1/reports/restore_reports.py \
  --package tools/current_runtime/generator131_source_tools_joint_r43_v1/reports \
  --inputs-sha256 b29697a8938e4877d548f9244c7c6ffda77e4413e1cf4a87a3f61e1337165125 \
  --output /tmp/heptatorch-generator131-r43-reports \
  --report /tmp/heptatorch-generator131-r43-report-restore.json
```

Every report is losslessly gzip/base64 encoded in pinned parts, with complete compressed and original-byte identities in `reports/INDEX.json`. The original 14,279,734-byte native report and 13,033,274-byte outer report are included in full. The public restorer was actually run and all eleven results were compared byte for byte with their originals; its receipt is `reports-restore/REPORT.json`. Restoring reports itself executes no native tests.

## Full operator evidence and qualification boundary

The full operator capsule is separately retained at the absolute path in `GENERATOR131_HANDOFF.json`: 182,826,688 bytes, SHA-256 `316ee71af4ad3937a4b4bc5b4bcf3c94e48ab01f87576c86d1983dbebe6f9c0c`. Its 103,560 logical files total 1,669,721,566 bytes. A fresh physical restore verified every file's full bytes and mode, and distinct inode pairs. The capsule itself is not uploaded in this source/report package; `operator-capsule/INDEX.json` and its original restore program identify it. Therefore this Git directory alone does not supply every raw owner frame or the entire 18,980-file source basis.

The source admission and 206 full source inverses passed. The native run preserved all recorded source inputs and all nine physical fields. The default `all: current-runtime` still names the older 800-function runtime; the existing `native-current-build` alias still targets the older 3,844-function build. This publication does not promote either entry or claim full PyTorch parity. New cumulative native changes require their own same-image qualification.
