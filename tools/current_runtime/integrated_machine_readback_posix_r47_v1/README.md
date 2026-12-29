# Complete machine readback for the combined C32 and query page-cache candidate

`READBACK.py` independently reads all 110 indexed physical source/client files,
the 64 cold source snapshots, every object and stderr file, the exact reconstructed
link request, the final image, and the original compiler/linker snapshots. It runs
the unchanged original builder source validator and original machine-stack
inspector. Every source call matrix and machine frame is decoded; the complete
inter-unit graph and every function's longest stack path are retained in the
compressed proof. The original 14 limits are unchanged.

This reader qualifies the machine evidence for a specific pinned candidate.
It leaves full SOURCE admission and numerical qualification null. It executes no
compiler, linker, runtime, or torch code. An audit hook rejects child processes
and network operations inside the reader.

## POSIX execution and evidence boundaries

`POSIX_EXECUTION.py` starts the isolated reader with a 600-second wall timeout,
4 GiB soft and hard `RLIMIT_AS`, an explicit working directory, and exactly
`PATH=""` and `LC_ALL="C"` in the environment. The reader observes and records
its actual `getrlimit`, working directory, environment, process identity, and
Python isolation flags. The execution receipt retains the full argv, stdin,
stdout, stderr, exit status, elapsed time, and controller identities.

The earlier portable cold build has a narrower observation record than the old
systemd qualification. This reader binds its complete original H launch program,
uploaded controller bytes and dependencies, authoritative terminal receipt, and
complete H logs. The pinned controller sets `RLIMIT_AS` before starting the
builder and applies a 600-second timeout. The cold builder's observed
`getrlimit` and inherited working directory were not recorded, so the reader
does not invent them. The original 65 compiler/linker argv, cwd and environment
are established by the unchanged original builder source; no separate runtime
audit of those launch arguments was captured. All 65 original process input,
output, exit, EOF and timing records are checked against their complete products.

This is explicitly a POSIX address-space profile. It is not cgroup qualification.
The older cgroup reader and its completed evidence remain unchanged in
`channels_layout_machine_readback_r47_v1`.

The portable cold controller is fixed at SHA-256
`b0000bd8f500aa51653097ff88abd44fd2c982b31b2c1ec05377dbad1c185826`.
A changed controller requires an explicit evidence review; this reader does not
accept arbitrary controller hashes supplied by a request.

## Archived execution

See `validation/r47-complex32-query-cache-machine-39d4e389-v1` for the completed
readback of image
`b19839bb3ce4b2c0e56bfab04c1d074105546f44b241e86b751f9f9d5e7f5662`.
That candidate contains the C32 source-v1 clients and query page-cache v1. Results
do not transfer to later source/client or query revisions.

`REVIEW_PROOF.py <validation-directory>` performs a read-only, independent local
recomputation of every archived graph path and checks the full execution receipt
and stream identities. It does not claim to re-decode raw objects locally.

To execute another native-host readback, prepare a fresh control directory with
the pinned `READBACK.py`, `POSIX_EXECUTION.py`, `REQUEST.json`, and cold H receipts,
then run `python3 -I -S -B POSIX_EXECUTION.py`. The request supplies exact absolute
file pins, the 110-file source index, original build and image pins, source
population counts, original limits, and cold execution bindings. Existing output
directories are refused so previous evidence remains intact.
