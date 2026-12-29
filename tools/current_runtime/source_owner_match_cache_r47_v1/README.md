# Exact original Owner parser caches

This package retains three executed cache attempts, exact controllers, controls
and full result bytes. The root MATCH_CACHE.py is v3; attempt-v1 and attempt-v2
retain the earlier implementations.

All three standalone runs executed the unchanged original Owner callable and
exact VM with its existing readbuf/output extensions. Every complete result
equals the uncached standalone result byte for byte: 2,956,006 decoded bytes,
SHA256 1bae00715b3ae2b220e4d008f99696d649a3fb670395a84369251b00276657de.
The compressed result is also identical: 431,419 bytes, SHA256
b9673ea396d0849e2a8555e844f11ecdea472c12953358b0e4423ccc1e0eb461.

| Attempt | Owner wall seconds | Owner CPU seconds | Peak RSS KiB |
| --- | ---: | ---: | ---: |
| v1 | 91.239748965 | 91.183389892 | 90,360 |
| v2 | 85.247379014 | 85.191705279 | 90,328 |
| v3 | 71.612406524 | 71.583573943 | 90,652 |

These are separate runs, not a paired CPU-speedup benchmark. Each observed
POSIX RLIMIT_AS 2 GiB and used a 180-second Owner alarm. They do not qualify
cgroup SOURCE or native execution.

## Exact scope

Only the pinned derived VM.call code can bind the cache. Its code object,
module binding, six literal regex patterns and Match-value uses are checked.
The first exact call installs copies of the re/json namespaces only in that
VM module and immediately restores global re.fullmatch. Other API objects
retain their identities. Namespace bindings are restored on exit and both
caches are cleared; receipt currsize values are pre-clear snapshots.

Regex caching is a typed LRU of at most 16,384 entries and 2,048 characters.
The JSON cache has at most 4,096 entries and stores only immutable scalar items
from flat dictionaries, returning a fresh dictionary every time. Other
callers, flags, types, oversized strings, nested/nonmapping JSON, mutable
bytearrays, decoder arguments and invalid input retain original operation
behavior. No model results are cached; HIA source remains unchanged.

v3 recorded 19,740,598 regex hits / 16,586 misses and 4,047,444 attribute hits /
520 misses. VERIFY_CACHE.py records 444 regex comparisons, 20 complete VM
pairs including 11 negatives, repeated cached execution, caller/code mismatch
delegation, eviction, restoration and JSON isolation/delegation. Returns,
errors, messages, counters, read/call traces and memory are compared.

## Full SOURCE v5 is a retained failure

The complete integration retains all 367 preceding assertions and adds two
restoration/immutability checks. The original runner and supervisor are
byte-identical. The original 180-second / 2-GiB cgroup gate timed out. All five
semantic populations and all query populations finished by 172.427329196
seconds; final proofs and final readback did not finish. Full SOURCE admission
is null. This historical c6d8 view run does not qualify later current110,
C32, rank-N or wide-integer sources.

controls/CONTROL_MANIFEST.json binds the executed closure. PREPARE_SOURCE.py is
the exact preparer; its inverse records 15 edits to seven preexisting files.
Original Owner/VM bytes and the derived VM reference are included. Transport
records preserve raw request, runner, launch, start, exit, witness and complete
logs for each own job. The paired validation package preserves the failed
terminal and pins the archive of omitted large artifacts.
