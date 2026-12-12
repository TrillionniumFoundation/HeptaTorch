# Observe resource limits after native startup

The resource controller previously read `/proc/<child>/limits` immediately
after `fork`. That observation could race with the child's own `setrlimit`
before `exec`, even though the native execution later used the intended limit.
The original 1347 gate's retained observation already records the correct
56 MiB limit; it remains unchanged in its original archive.

The updated controller waits for its first actual successful native response,
then reads the actual soft and hard `RLIMIT_AS` using `prlimit`. Both must equal
56 MiB before the exhaustion experiment continues. No cases, limits, error
expectations or Owner assertions were removed.

The exact same 1347 source/image was executed again. All 408 frames and 417
Owner observations passed, including two actual OOM refusals, non-LIFO release,
equal-capacity recovery and 130 stale-handle refusals. The corrected observation
is bound to completed native frame 1 in `limit-observation.json`.

The archive contains every actual request/response, complete retained Owner
snapshot, process record and exact executed controller/observer/transport source.
Restore it into a new directory with:

```sh
python3.12 -I -S -B evidence/rankn-resource-limit-observation-20261212/restore.py \
  --output /absolute/new-resource-records
```

This is a test-observation correction. The HIA source and native executable did
not change, and the preceding original gate is not relabeled as a runtime bug.

The first archive-restoration attempt rejected the complete 33,740,720-byte
request stream because the reused reader had a 20,000,000-byte per-file bound.
That initial reader and failure receipt are retained. The current reader allows
64 MiB per file while preserving every path, type, mode, exact size and digest
check; all 147 complete originals were then restored and verified successfully.
