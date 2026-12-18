# Original E48 two-cold profile execution

`execute.py` runs the complete, unchanged E48 profile CLI after both actual
cold builds have completed. It requires the exact SHA256 of each original
outer and inner `build.json`; it neither creates replacement build receipts
nor supplies placeholder digests. Its consumer lock covers both executable
source files in full.

The component repository is the actual 209-file desktop deployment recorded
at commit `c4ce87097d5bed2eb294ba6d940f1ef7532d2508`. Every component's complete
bytes, original Git blob, mode and actual deployed physical identity is
checked against that deployment's unchanged manifest and receipt.

The original `source_interpreter.select` reads both original cold plans and
selects their recorded CPython 3.12.16 executable. The exact original
`basis/source_runner.py` runs the unchanged profile command with its
1,200-second limit, 15-second cleanup, 4 GiB address-space limit and one CPU.
The child independently reselects its source reader from the actual plans.
The original two-cold reader, all 96 native artifacts, complete dense30
partition, 3,485 source functions and canonical800 inverse remain required.

The output retains `execution-plan.json`, the original process request,
terminal and complete stdout/stderr, unchanged `original-profile/profile.json`
and `original-profile/admission.json`, and a separate wrapper report. A failed
original CLI remains a failure and all existing process output is retained.

`preserve.py` archives the complete execution output, all original wrapper
inputs, the original profile's full physical input population, both complete
admission input maps, the complete isolated source-reader output and the
actual interpreter. It records original physical identities and modes, stores
identical byte payloads once, rereads every original, and independently reads
every ZIP member to EOF with CRC and SHA256 checks. It never rewrites a
receipt or changes a failed execution into a successful admission.

## Validation before actual two-cold execution

Both source files were parsed and compiled by Python. The execution CLI's
argument interface was exercised with `--help`. The archive was actually run
on an explicitly failed source-only fixture through the original bounded
process runner: exit zero, 1.523241727 seconds, 942 stdout bytes, zero stderr
bytes and both EOFs. Its seven original files totalled 15,482,687 bytes and
were represented by six distinct full payloads. The complete ZIP is
4,368,709 bytes, SHA256
`3fd38c48e6c11419d97e7d8c56fc75564fd9963a33ffaea0eb9b15b5db8e33ce`.
Both changed-content and changed-mode controls were rejected. The fixture's
failure status remained a failure in the complete archive report.

These checks validate archival and the command interface. The actual profile
CLI has not yet been executed by this package at publication time. Its four
actual build hashes must come from the completed independent builds. No
compiler, HIA image, Torch workload or original numerical test was executed
by these preparation checks.

The complete preparation records are in
`reports/f64_factory3485_noalias_profile_execution_v1/preparation-v1`.
