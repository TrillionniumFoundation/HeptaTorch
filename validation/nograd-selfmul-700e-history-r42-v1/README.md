# Complete 700e self-multiplication development history

This is the complete recoverable history behind `tools/current_runtime/nograd_selfmul_joint_r42_v1` at commit `f6e36f63b6984a4c4afa3973db6ab65448b1c241`. It preserves 20,740 original regular files containing 724,985,740 bytes, including complete source and client inputs, cold-build products, original and derived tests, raw native exchanges, original failures, corrected executions, and PyTorch reference captures.

## Contents and verification

The exact restore package is isolated in `package/`: 407 UTF-8 files containing 53,013,819 bytes. Its compressed archive is 39,110,236 bytes with SHA-256 `948e82a9de2603833ff1272d47c8c821a63911cc9fc71497ce7f4f4e6b086fc9`. The decoded complete member manifest is 4,921,546 bytes with SHA-256 `8da0cece531930f8139c761ef2de7c76a0b6eed55e4bb112dac09ea90b209c63`.

The original producer restored every file and fully read back its bytes. A separate root controller then decoded and read the complete archive again, checked all 20,740 member names, modes, lengths and SHA-256 values, and checked that every package input and all nine recorded physical fields stayed unchanged. Every package file was also fully read from staged source, uploaded as a Git blob and fully read back from Git. `ROOT_QUALIFICATION.json` binds these checks to the authoritative completed process; `root/` retains its controller, exact request, complete bound inputs, report and process status.

## Restore

Use a fresh absolute destination, an existing destination parent with at least 824,985,740 available bytes, and a fresh report path outside the destination:

```sh
python3 -I -S -B package/restore.py --package /absolute/this-directory/package --inputs-sha256 b13f9b028935325be848094828577fd8ca5fc89c457a879b5f6e812e787ef9bc --output /absolute/new-history --report /absolute/history-restore-report.json
```

The original restore program checks exact package membership before decoding, validates the complete compressed streams and member manifest, refuses links and unsafe member paths, writes each regular file into the new destination, applies its recorded mode and reads every restored byte back. It does not execute the archived native binaries. Original inode identifiers are historical records; restored files receive new filesystem identities.

## Historical results and subsequent code

This archive preserves the original 700e image's four obsolete no-grad-refusal failures and four transpose-output stride differences exactly as observed. Its explicit derived admission tests and full numerical regressions remain separate records. The later layout implementation and its independently executed 20/20 comparison are published at commit `1e2c06698c0f2810deaad61947d6459fea6216a5` in `tools/current_runtime/selfmul_layout_joint_r43_v1`.

Restoring historical evidence does not grant qualification to a different runtime, the complete 35-group/16,365-case suite, or full PyTorch parity. The purpose of this package is to make the published implementation's entire development record recoverable without modifying its original result files.
