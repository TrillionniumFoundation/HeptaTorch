# State loading on the current twelve-module client

This directory composes the bounded native state loader onto the complete
`cd934cf660a83948dcd8c320c57b609fa54b752c` metadata66 client. The native source,
cold builds, fixed reference, original failures and complete wire records are
published in [load_state_dict_v1](../load_state_dict_v1/README.md).

Only `_tensor.py` and `nn.py` change. Complete byte and AST inverses preserve
all earlier methods and classes; the other ten modules are byte-identical.
The loader definitions are identical to the original published implementation.
The current ROOT client and the actual replayed client match in all twelve files.

## Observed results

The complete immutable primary packet was reconstructed from 286 Git files,
with bytes, SHA256 and Git object identifiers checked before replay. Its public
entry restored 3,127 originals (311,858,233 logical bytes), regenerated both
complete source candidates, reinspected both complete 66-product cold records,
and replayed 260 historical native sessions / 34,219 frames. Its actual
controller completed in 53.762200872 seconds, exit 0, complete stdout/stderr,
and zero stderr bytes. Earlier failed populations remain failed.

The current-client reference adapter then completed in 2.262232314 seconds,
exit 0, complete stdout/stderr, and zero stderr bytes. Its unchanged core
completed in 1.824570342 seconds and required:

| Population | Result | Frames |
| --- | --- | ---: |
| Fixed ordinary state-loading cases | 74/74; 22,003 exact fields | 11,071 |
| Native boundary controls | 18/18; 182 checks | 766 |
| Cross-session refusal | 1 case / 2 sessions; no copy command | 39 |
| Total | 93 cases / 94 sessions | 11,876 |

These executions are offline reconstructions and replays of complete recorded
native conversations. They do not rerun Torch, a compiler, linker, or native
Tensor executable. Every profile change is restricted to the binding path and
the full twelve-module pin map; its inverse reproduces the original profile.
The original plans, observers, reference, wire bytes and comparison policies
remain unchanged.

The adapter references 780 existing files / 11,351,016 logical bytes and records
their fresh physical identities. It does not copy that large payload or claim
that restored files retain their historical physical identity. All actual
records, controller streams and input ledgers are retained in the durable
execution directory; the JSON files here are the complete reported results.

## Portable verification

First run the primary packet's `verify.py` into a new directory, as described in
its README. Prepare the complete twelve-module baseline from the exact
`cd934cf660a83948dcd8c320c57b609fa54b752c` commit. Use this commit's
`bindings/python/heptatorch` as the new client. The pins in
`composition_proof.json` bind every baseline and candidate file.

Run the adapter with absolute paths; the output directory must not exist:

```sh
python3 -I -S -B current12_reference_adapter_v2.py \
  --packet /absolute/repo/tools/current_runtime/load_state_dict_v1 \
  --entry /absolute/primary-replay \
  --baseline /absolute/cd934-baseline/heptatorch \
  --client /absolute/repo/bindings/python/heptatorch \
  --core /absolute/repo/tools/current_runtime/load_state_dict_current12_v1/composition_core.py \
  --proof /absolute/repo/tools/current_runtime/load_state_dict_current12_v1/composition_proof.json \
  --output /absolute/new/current12-replay
```

## Scope and custody

The accepted native copy remains same-session, equal-shape, equal-dtype
F32/F64, rank 0–4, at most 256 elements, and an ordinary contiguous leaf
destination. It retains the destination Tensor, public handle, Storage, Version,
gradient binding and optimizer references. Source strided layouts are bounded
by the native admission checks. `assign=True`, casts/devices, loading hooks,
extra-state protocols, serialized checkpoint formats and public copy autograd
remain open.

The original first 688-frame boundary capture has an explicit raw-record gap
in the primary packet. This replay does not recover it. A later temporary
local ROOT replay and packaging directory were also removed by an environment
reset; this independently recorded remote execution has new identities and
does not replace missing historical raw files. The earlier complete agent
composition capsule remains preserved separately.

This increment does not promote the default runtime and closes no full
PyTorch gate. All seventeen broad acceptance gates remain open or in progress.
