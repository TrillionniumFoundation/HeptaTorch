# Exact Torch2.15.0+cpu recovery for independent new CI observations

The ten public wheel files are fixed by exact URL, size and SHA256 in FIXED_INPUTS.json. Dependency versions come from the original complete resolution and install reports; this workflow never resolves a new dependency set.

The old site inventory contains15,400 files /794,430,212 bytes. Its complete5,195,588-byte manifest is SHA256 `87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352`. This is a file-content inventory, not a system dynamic-library or complete execution-environment qualification.

## Byte relationships

1. Every entire wheel is read and checked before and after installation.
2. Every ZIP member is read to EOF, CRC-checked and hashed; all wheel RECORD entries are validated against those complete members.
3. Pip installs all ten local exact archives with --no-index, --no-deps, --no-compile and no cache. The actual new pip package and Python interpreter are independently recorded.
4. The new installed site must have exactly the same15,400 paths.
5. All package code, binaries and unlisted metadata must match the old file bytes exactly.
6. Only23 explicitly named generated paths may differ: ten direct_url.json files, three console scripts and ten RECORD files.
7. direct_url.json retains the complete old archive metadata and changes only the exact new local wheel URI. Console scripts retain their complete old bodies and change only the Python shebang.
8. Every new RECORD row is checked against the new full file manifest. The complete old RECORD bytes are reconstructed from the same explicit ownership/path rows and old full hashes/sizes, then required to match the original whole-file pin. Both complete versions are saved.
9. The only RECORD relocations are the four exact historical bin/share mappings listed in the lock.
10. The complete new physical site is read again before and after the numerical reference.

No old inode, process, Python/pip executable, system library or numerical result is inherited. A changed pip-generated script template or unexpected RECORD form fails the strict gate; it is not silently normalized.

## Resources and histories

Download is a new preparation stage:60 CPU /600 wall /630 outer /256MiB. Installation plus full audit uses90 CPU /120 wall /150 outer /2GiB. Numerical reference has its own unchanged90 CPU /120 wall /150 outer /2GiB and AVX2/thread1 constraints. The download/preparation stages do not consume or extend the reference's90-second CPU budget.

RUN_EXACT_ONCE.v2.py observes actual pipe EOF and reaping, uses a Linux subreaper, accounts complete waited-child CPU, detects surviving descendants and captures a bounded failure cleanup. When CI explicitly requires it, the supervisor reads its real cgroup v2 memory.max, memory.swap.max, memory.events, memory.stat, cpu.stat and available memory.peak before/after. Local AS limits are not substituted for cgroup accounting.

The preparation-time programs have not yet been executed in Python. Their full prepared v1 and hard-CPU compatibility inverses are retained. The historical original install script's early RECORD relocation failure is also retained as history; its later successful site manifest is the content source. No historical reference/model/native run is repeated.

The once workflow is owned by the root agent, which is the only writer of main. This directory itself contains no ref write or scheduled task.
