# Exact-source CPU oracle: top-level wheel metadata correction

This successor fixes one distribution-metadata selection condition in the canonical source builder. The immutable PyTorch source remains `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; all original build, dependency, process, readback and source identity requirements remain in force.

## Actual precursor result

Run `51699387761`, job `159816855004`, at HeptaTorch commit `1a10961ac27f73c7081cc21e97758905292563fb` completed with a dependency-stage failure. Its complete original terminal and complete 1,428,217-byte build report are retained in this publication. The source inventory reached 144,324 files across 62 repositories, with 2,464,659,594 tracked source bytes and 38 canonical checkout materializations. All 237 source and dependency process records are retained. The final dependency download process exited successfully and 25 wheel files were retained.

The subsequent metadata uniqueness check raised `one complete wheel distribution metadata`. The original report does not identify the first failing wheel or expose that wheel's metadata member list. CPU compilation and Torch import had not started; the failed precursor does not qualify an exact-source oracle.

## Correction

The `wheel_details` selector now requires `name.count("/") == 1` when selecting a distribution's `.dist-info/METADATA`. The binary distribution format places the distribution metadata directory at the wheel root. Nested vendored metadata remains part of the fully read wheel payload, but is not selected as the enclosing wheel's distribution identity. The selector still requires exactly one complete top-level Name and Version.

All member path checks, duplicate-path checks, complete member reads, CRC verification, source and file budgets, full-wheel before/after identities, and the 4 MiB bound for collected metadata remain byte-identical. The `collect` condition is unchanged, including nested metadata. Original dependency versions, wheel hash locking, source checkout comparisons, CPU build flags, process deadlines and stopped readback remain unchanged.

`complete-derivation.json` records the exact before/after program pins, complete inverse checks, every input leaf change and whole 29-file review (2,926,618 bytes). Only `wheel_details` changes behavior among 37 top-level functions. The driver changes its namespace constant only. The successor uses 22 runtime inputs, six Python files and 24 checkout files. Existing files and consumers remain available at their original pins.

## Execution

The new workflow is `.github/workflows/hia-pytorch-frozen-source-cpu-wheel-metadata.yml`. It uses the original `frozen-pytorch-cpu-canonical` job and run/attempt output scope, unchanged 354 minutes of explicitly timed non-checkout steps within a 360-minute job. Its new namespace and trigger avoid starting the old failed workflow again. The preflight performs actual isolated CPython parsing and compilation; the original source build and complete stopped reader run unchanged after input binding.

A new successful run is required to establish that the observed dependency failure is closed. At publication time no new CPU build, Torch import or numeric comparison is claimed. Existing portable consumers are pinned to the original producer and must receive a separate explicit successor authority binding before accepting this producer. The 17 full PyTorch acceptance gates remain unchanged.

Format reference: [Binary distribution format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/).
