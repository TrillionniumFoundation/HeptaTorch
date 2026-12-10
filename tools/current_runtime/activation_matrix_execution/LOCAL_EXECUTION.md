# Local process capture and independent replay

`run_local.py` records a real local invocation of the unchanged `run.py`
supervisor. It writes the launch intent and immutable input snapshots before
starting the child, then retains the actual PID, exit status, elapsed time,
complete stdout and stderr, both EOF observations, and a final input reread.
The original supervisor still admits both complete cold builds and the full
source inverse before starting a matrix worker.

`read_main_local.py` checks this actual local process chain, including the
supervisor PID and parent PID observed by the worker. It replays every original
native request and response, tensor and Owner assertion, and reference-custody
predicate. It requires the original terminal evidence census. No remote job ID
or remote durable-publication status is synthesized. The existing remote reader
and its historical failure records remain unchanged.

The complete reader inverse has four declared changes: its description, the
outer process admission, the run-ID argument, and locating a frozen case module
through the qualifier's declared `HERE`. The latter permits an integrated-image
worker to retain its original component's case matrix. The resource adapter
changes only its description and the pinned shared-reader path and hash.
`verify_local_derivation.py` recovers both complete original files byte for byte.

## Execute

Supply an execution spec with actual cold-build receipt hashes, the fixed
reference interpreter, and a shared oracle lock. Use fresh, separate paths:

```sh
python3 -I -S -B tools/current_runtime/activation_matrix_execution/run_local.py \
  --spec /absolute/spec.json --expected-spec-sha256 SPEC_SHA256 \
  --output /absolute/live-envelope \
  --process-output /absolute/local-process \
  --expected-wrapper-sha256 bb4676f10376cd086a3e7342d520bbb8813da68ec9aa35f598a48066078cd394
```

After a successful actual worker exit, invoke `read_main_local.py` with the
original seal, spec, `local-process/process.json`, stdout and stderr paths and
their hashes. `--expected-outer-run-id` must equal the UUID in that original
process record. `--expected-reader-sha256` binds the complete reader source.
The readback output must be outside the original live evidence directory.

The source inverse is independently repeatable without Torch or a native child:

```sh
python3 -I -S -B tools/current_runtime/activation_matrix_execution/verify_local_derivation.py
```

An actual early-failure control was also executed using an incomplete spec. The
unchanged supervisor exited with code 1; its original empty stdout and complete
error stream were retained through EOF. The local reader rejected that real
nonzero outcome. `--failure-process /absolute/local-process/process.json`
rechecks such an original control. This transport check and the source inverse
grant no numerical, lifecycle, resource, canonical-runtime or full-PyTorch
qualification; each complete matrix still needs its own successful execution
and independent physical replay.
