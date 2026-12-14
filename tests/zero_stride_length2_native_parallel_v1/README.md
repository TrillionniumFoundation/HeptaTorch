# Exact independent parallel partitions of the native 215 boundary gate

This package changes scheduling of the remaining 483 immutable batches from
`zero_stride_length2_native_v1`, commit
`f735e2868fe68656826b6742ee31171c6b872b64`. The first 64-case batch was already
executed, fully replayed, sealed and accepted by its complete supervised process.
The five original files remain byte-for-byte unchanged. All 29,920 original
reference observations, all constructor geometry, every numerical predicate,
every full Owner snapshot, rollback, release and complete raw replay are retained.

For `N` workers and worker `W`, the assigned batches satisfy
`index > 0 and (index - 1) % N == W`. Worker directories must be new and distinct.
Each worker runs its assigned batches in original index order. The original
64-or-16 case batch boundaries and per-case native session operations do not change.
No worker claims acceptance of the whole matrix. The final union must include
the previously accepted batch zero and all 483 remaining batches exactly once,
and cover original indices 0 through 29,919 exactly once.

`worker.py` pins the complete original five-file producer. It applies ten exact
single-occurrence substitutions to the original `live.py`, verifies the complete
inverse byte for byte, and verifies that every AST node outside `main` remains
identical. These substitutions replace phase parsing, output creation and batch
selection, add explicit worker provenance, adjust assigned-subset denominators,
and check the additional adapter's identity. They do not change `gate.py`, any
numeric or Owner function, original raw capture/replay, sealing, reference
admission or full source/build ancestry checks. The exact transformed source hash,
complete inverse hash, adapter identities and original identities are recorded in
each batch report, checkpoint and worker report.

Each worker preserves the original full build, source, 114-artifact and complete
fresh-reference admission before and after its assigned work. Its shared producer
and reference are read-only: this phase imports no Torch, takes no private-prefix
lock and uses Python `-I -S -B`. All native children, raw outputs, checkpoints,
archives, progress, supervisor receipts and streams are private to that worker.
All source inventories are checked again before successful completion.

`run.py` uses the unchanged original process-tree supervisor. Successful worker
acceptance requires actual exit zero, complete stdout/stderr EOF, exact whole
stream hashes, empty stderr and no forced cleanup, leftover descendant, timeout
or execution error. A numerical failure or interrupted worker remains a failure;
it does not reduce the denominator or cause an unchecked fallback.

Example (repeat with worker IDs 0 through 7 and distinct output directories):

```sh
python3.12 -I -S -B tests/zero_stride_length2_native_parallel_v1/run.py \
  --first /path/to/accepted-first64 \
  --repository /path/to/frozen-v2-repository \
  --binary /path/to/common1999-a/native/heptatorch \
  --build-report /path/to/common1999-a/native/build.json \
  --reference /path/to/collection-v1 \
  --output /path/to/parallel/worker-0 --worker-id 0 --workers 8
```

The native domain remains Half/BFloat16, fixed rank-five zero-stride length-two
view geometry with the eleven published layouts and 1,360 ordered boundary pairs
per dtype. This finite matrix is not an exhaustive proof over every input or
geometry, automatic backward, or a completed PyTorch rewrite. Source publication
is not execution acceptance; complete actual worker and final-union evidence is
required separately.
