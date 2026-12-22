# Module checkpoint hooks and extra state

This increment adds the four public checkpoint hook registries,
`get_extra_state` / `set_extra_state`, and `_save_to_state_dict` to the Python
Module frontend. State export now calls each child's `state_dict`, allowing
subclass overrides and hooks to compose in the same recursive order as the
pinned PyTorch implementation. Loading retains the existing native state-copy
operation and destination Tensor, Storage, Version, gradient, and optimizer
references.

## Executed results

The two observers were fixed before reference capture and run unchanged on
real PyTorch **2.15.0+cpu**, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, under Python **3.12.16**. The
candidate uses the same interpreter with site packages disabled. The official
[pinned Module source](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/modules/module.py)
supplies the interface and ordering contract.

| Fixed population | Before implementation | Candidate |
| --- | ---: | ---: |
| Checkpoint control observations | 2 / 41 | 41 / 41 |
| Actual native F32/F64 state observations | 0 / 14 | 14 / 14 |

The control cases cover hook order and removal, shared children, metadata,
subclass save/load overrides, private compatibility entry points, extra-state
inheritance, strict and non-strict key lists, checkpoint migrations, and
observable partial effects when a hook raises. The Tensor cases compare
values, aliases, existing gradients, object and Storage identity, Version
increments, persistent buffers, `keep_vars`, and callback-held aliases after
export failure.

All 14 candidate native sessions close cleanly after **636 complete protocol
frames** on the unchanged joint image
`aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`.
The 14 baseline sessions retain their 218 complete frames and transport aborts
following the missing-interface exceptions. They are failed historical runs.
The first control comparison used Python 3.13 for the candidate and matched
40 / 41; the sole difference was that interpreter's built-in `AttributeError`
message for assigning to a slotted callable. Both the failed comparison and
the matching-interpreter rerun are retained. No expected observation changed.

The 62,248-byte archive contains all 213 retained report and trace files,
including every request and response byte, terminal records, reference output,
baseline output, candidate output, execution commands, and exact source-module
identities. It does not contain an independently rebuilt native executable.
The source identities describe the client actually executed at capture time;
later frontend additions have their own integration validation.

## Verify the saved record

### Current client integration

A separate fresh run composes this implementation with the current Mish/SELU
frontend. It passes all 41 control and 14 native state observations, the 16
Module regressions, and the 25 SGD regressions. All 56 native sessions close
cleanly after 1,648 complete protocol frames. The native image is unchanged.

[`evidence/current-client.json`](evidence/current-client.json) records an
independent complete-stream check. The 401-file
[`current-client-records.tar.gz`](evidence/current-client-records.tar.gz)
archive contains the exact twelve-module client, frozen observers and
references, comparison reports, and all request/response streams and terminal
records. Its size is 248,553 bytes and SHA-256 is
`3ce1a4a8fdb670183abf2816242d43ad26b9c8a9881d78fb4e6a5bad0d65fd62`.
This records the client before the separately developed F64 L1 increment.

Recheck the exact source bytes, both reference comparisons, regression reports,
and all 1,648 complete native frames without starting a native process:

```sh
python3 -I -S -B tests/python_module_state_hooks_v1/verify_current.py
```

### Original comparison history

From the repository root:

```sh
python3 -I -S -B tests/python_module_state_hooks_v1/verify.py
```

This command checks the archive identity, reruns all five retained comparison
histories, verifies both frozen observers, and independently parses the full
native request/response streams and frame indices. It checks command ordering,
all frame digests and complete extents, unchanged image identities, and clean
candidate process termination. This is a saved-record check, with no new Torch
or native process execution.

## Run fresh comparisons

Use fresh output paths so earlier observations remain available. Run both
backends with the same Python minor version when comparing exact built-in
exception messages:

```sh
python3.12 -I -B tests/python_module_state_hooks_v1/observe.py \
  --backend torch --output /tmp/state-hooks-reference.json
python3.12 -I -S -B tests/python_module_state_hooks_v1/observe.py \
  --backend heptatorch --bindings bindings/python \
  --output /tmp/state-hooks-candidate.json
python3.12 -I -S -B tests/python_module_state_hooks_v1/observe.py \
  --reference /tmp/state-hooks-reference.json \
  --candidate /tmp/state-hooks-candidate.json \
  --output /tmp/state-hooks-comparison.json

python3.12 -I -B tests/python_module_state_hooks_v1/observe_native.py \
  --backend torch --output /tmp/state-hooks-native-reference.json
python3.12 -I -S -B tests/python_module_state_hooks_v1/observe_native.py \
  --backend heptatorch --bindings bindings/python --binary /absolute/path/heptatorch \
  --trace-root /tmp/state-hooks-native-traces \
  --output /tmp/state-hooks-native-candidate.json
python3.12 -I -S -B tests/python_module_state_hooks_v1/observe_native.py \
  --reference /tmp/state-hooks-native-reference.json \
  --candidate /tmp/state-hooks-native-candidate.json \
  --output /tmp/state-hooks-native-comparison.json
```

## Behavioral change and scope

State export now exposes successful earlier writes in a supplied destination
when a later child or hook raises. This matches the upstream recursive
contract and keeps aliases retained by callbacks live until their explicit
release or session close. Public save post-hooks must return `None`; load
post-hooks may edit the shared missing/unexpected-key lists in place before
strict validation. Extra state is a shallow Python object reference.

Tensor copies and detach operations continue to execute in HIA. This increment
does not add new kernels or change the native copy's supported dtype, device,
shape, `assign`, or casting domain. All seventeen complete subsystem gates
retain their existing status.
