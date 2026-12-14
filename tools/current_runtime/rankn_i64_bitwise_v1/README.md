# Native rank-N I64 bitwise operations

Six HIA functions add broadcast bitwise_and/or/xor to index-select1434. The
composer proves a complete parent byte inverse and retains all 1,433 operation
bodies; only the outer dispatcher changes. The 1,440-function source compiles
into 28 fresh native objects. Python composes/builds source and observes tests;
the linked HIA ELF performs every tensor operation and allocation.

| Identity | SHA-256 |
| --- | --- |
| Source | `e286f33b179e16a626cc10be9b2267070e5006154423bf59ae510a8fd7c22b51` |
| Executable | `c9e398936f24edadef2f5bbee9ea9e00ff1f06fac93efd0651eeb7b3d6861fa8` |

Select `--profile i64_bitwise1440` using the
[one-command builder](../rankn_current/README.md). This explicit component does
not promote the canonical runtime.

Actual native testing passed 2,559 independent Torch pairs and 7,677 requests:
7,485 matching outputs and 192 broadcast refusals. All 4,956 default layouts
that differ from contiguous clones matched, including exact physical I64 bytes.
Twelve lifecycle cases, malformed/stale-handle requests, same-frame composition,
late rollback, three actual allocation refusals under measured 56 MiB RLIMIT_AS,
and three same-process recovered outputs passed. Independent replay checked
all 8,109 frames and 368 rejected transactions, with selected physical snapshots.

See [protocol](PROTOCOL.md), [tests](../../../tests/rankn_i64_bitwise/README.md)
and [records](../../../evidence/rankn-integer-kernels-20261212/README.md). These
finite CPU no-gradient results do not establish full PyTorch API, autograd,
device or system compatibility. Changed combined images need fresh execution.
