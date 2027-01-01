# Compact-compiler HIA runtime installation

This separate package contains the exact 88f4 HIA runtime compiled by the self-hosted MOV32 compiler. The complete executable is **16,441,344 bytes**, SHA256 `dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760`. Its measured size is 327,680 bytes below the earlier image. All 4,540 runtime functions and 64 HIA units are unchanged.

## Install and verify

Run from the repository root on Linux x86-64 with Python 3. Choose new output directories.

```sh
python3 -I -S -B runtime/current88f4_mov32_release_v1/INSTALL.py --output "$PWD/.heptatorch-88f4-mov32"
python3 -I -S -B runtime/current88f4_mov32_release_v1/ENTRY.py --package "$PWD/.heptatorch-88f4-mov32/package" check
python3 -I -S -B tools/current_runtime/current88f4_mov32_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-88f4-mov32" --entry "$PWD/runtime/current88f4_mov32_release_v1/ENTRY.py" --output "$PWD/.heptatorch-88f4-mov32-smoke"
```

The installer verifies all 47 immutable parts, every archive member CRC/hash and complete compression stream, and all restored bytes and modes. It restores **130 files /50,352,162 bytes**: the complete 113-file source package, 14 Python client files, executable, license and upstream notice. Installation uses the checked-in files and standard Python library, without network or a historical CI download.

The source profile and its executed builder bind the new compiler explicitly; the original source82 builder remains part of the package. The fixed original client comes from the complete earlier native60 capture. The separate high-rank Adam candidate is outside this source package.

## Actual installation results

The package build completed in 6.507912792 CPU seconds and 6.697925400 wall seconds under the original 60/90-second, 512 MiB bounds. A fresh complete installation passed in 1.445368164 CPU seconds and 1.452202140 wall seconds.

The original public smoke worker was changed only at the manifest, source-entry and image identity constants. Its complete forward/reverse relation is retained. All source checks, numerical comparisons, two case definitions and resource bounds are unchanged. Actual unique session8611 passed: one F32 SGD update and one BF16 SGD update on rank5 tensors, **64 complete frame pairs**, exact parameter/gradient/momentum bytes and metadata, both real pipe EOFs, exit0 and all owned processes gone. Total worker/native CPU was 3.246637 seconds and wall was 3.281064 seconds under the original 90/120/150-second and 2 GiB envelope. No new Torch execution was used.

All 28 original build/install/worker/supervisor records are preserved as complete byte payloads with an exact inverse at `reports/current88f4-mov32-release-install-v1/ORIGINAL_FILES.json`. The full release manifest, installer and source-entry derivations are included. Checkpoint205 records the exact publication inputs.

The complete old/new machine equivalence and the independent formal CI stages remain separately identified work. These two installation cases do not establish full PyTorch compatibility or transfer the broader old-image test results. The earlier 88f4 release remains available with its existing case records.
