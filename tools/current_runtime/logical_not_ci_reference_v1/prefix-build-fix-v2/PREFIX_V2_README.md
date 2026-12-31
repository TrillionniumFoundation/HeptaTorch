# Independent reference CI: complete first-failure repair

The failed run is 52862028386 / job 163645736207, head 6658bcfd24dd77f56778a3c566d82b0b4ed97cb8. Its original reports and streams remain evidence. The complete configure stream reports both _lzma and _bz2 as missing. The complete install stream also contains AF_UNIX path overflow and ignored make libinstall errors. A successful make return code alone did not establish a usable prefix.

## Exact production replacements

Replace the existing BUILD_OFFICIAL_CPYTHON_PREFIX.py with the 27298-byte v2 source, and RUN_REFERENCE_ENVIRONMENT_PIPELINE.py with the 18686-byte one-pin v2 source. Keep their installed filenames unchanged. CI_INSTALL_MANIFEST.v2.json updates only those two rows, five identity fields. The original seven-control arrangement, 29 checkpoint files, full123 restoration and namespace bodies do not change.

Before running the five-stage pipeline on the new fresh runner, execute INSTALL_CPYTHON_COMPRESSION_BUILD_DEPENDENCIES.sh with one fresh absolute evidence-directory argument. It installs the two named Ubuntu development packages libbz2-dev and liblzma-dev through apt. Preserve update.stdout, update.stderr, install.stdout, install.stderr and actual-packages.tsv in always-run evidence capture. No Python prefix is removed or modified by this setup script. Actual package versions are observed, not invented or inherited.

The new prefix builder requires both actual dpkg installed records, all installed liblzma headers, bzlib.h, and the actual resolved link libraries. These complete bytes join the existing initial/final input reads. It records all configure results emitted for the unchanged original37 tuple. The six external-library checks must exist and say yes; absent configure rows for unconditional modules do not substitute for their original actual imports.

The new temporary root is /tmp/htpy- followed by the first16 hexadecimal digits of SHA256 of the fresh official-python output path. It is create-only, private0700, and owned by the actual service user. It never reuses or removes an existing root. A real AF_UNIX bind/listen/close probe runs before the four original build processes. All four processes receive this short TMPDIR. The probe deletes only its exact newly-created socket and directory. Complete make-install stderr must contain no Python traceback, AF_UNIX overflow or ignored make Error.

## Checks actually performed here

The local executor ran all Python AST/compile checks, both full source inverses and all nine unchanged original helper bodies. The separate local fixture run passed59 checks, including the actual first configure/stderr rejection, all37 missing-module mutations, duplicate configure declarations, wrong dependency status and allowed ordinary pip PATH warnings.

The first full local socket regression was blocked at socket(AF_UNIX) by PermissionError EPERM in this local execution environment. That failure is retained explicitly. No local AF_UNIX or forkserver PASS is claimed. The default test script still requires those real socket and multiprocessing tests; only the explicit --fixtures-only invocation produced the local59 report. Run the default script in the GitHub runner if installing its test folder; production also independently executes its own actual socket probe. Full regression test inputs are the exact before/new prefix, both inverse files, new pipeline, original smoke and two actual configure/install streams. The ledger gives their required local basenames.

## Unchanged qualification boundary

The official CPython source is still the exact 20839652-byte Python3.12.16 archive with SHA256 b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c. The original download, complete source census, whole final source reads, four process supervisor and observer remain intact. Configure/build/install/observe retain90/360/120/30 per-process limits under original600 CPU,600 alarm,610 service,4GiB and Nice19, with no CPUQuota property.

All37 actual imports, pip-only base_prefix==prefix, original11 wheel/RECORD checks and every731+244 numerical case remain required. The failed output is never retried in place. All preparation qualification fields are null until a new genuine CI execution completes.

Repository writes and CI launch remain owned by root. The independent reference binder and actual731/244 collection driver will bind the new exact prefix/pipeline source identities; they do not consume the failed prefix or old H environment qualification.
