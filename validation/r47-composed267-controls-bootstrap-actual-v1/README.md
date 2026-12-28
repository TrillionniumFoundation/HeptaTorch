# Complete SOURCE controls recovery: actual execution

The unchanged 6,563-byte `PREPARE_CONTROLS.py` from the published 90-file package was executed once in a fresh directory under observed 180-second / 2-GiB cgroup limits. It completed with exit code 0 in 0.2225101160001941 seconds and produced 411 stdout bytes and zero stderr bytes.

All 90 package files, all 58 restored original control files, and all 55 fixed SOURCE dependencies were read completely and checked against their fixed lengths and SHA-256 values. The 7,813,432-byte original reference was restored exactly without parsing and re-encoding its JSON. The original SOURCE, its models, compilers, linker, Torch, and native tests were not re-executed. This record adds actual evidence for the bootstrap only; the published 90 files remain unchanged.

`actual/` contains the complete new request, launch, live cgroup observation, both terminal unit observations, receipt, independent stdout/stderr, final report and outer PTY records. `controls/` contains the exact isolated runner and unchanged supervisor/observer used. `staging/` records the explicit same-byte construction of the package used for this execution. `restored/RECOVERY_REPORT.json` pins every recovered file. `VERIFICATION.json` records the subsequent full readback.

The separate 44-part large inverse archive is still awaiting complete Git transfer. Its existing host/source qualification is not reclassified by this bootstrap execution.
