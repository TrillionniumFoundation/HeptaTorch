# ELU, CELU and GELU on the joint HIA runtime

The current Python client exposes `functional.elu`, `functional.celu`,
`functional.gelu`, `nn.ELU`, `nn.CELU` and `nn.GELU`. These entries route to
native HIA forward and saved-input backward operations. Python validates and
encodes the call arguments. The module classes retain their configuration,
training state, exports and upstream `extra_repr` behavior.

This increment reconnects the previously qualified activation frontends to
the current checkpoint and F64 L1 client. It also provides the complete
scientific records and executable qualification entry that were missing from
the earlier GELU source publication.

## Executed current-client results

The unchanged 2,944-case plan and original PyTorch observations were applied
to the actual current twelve-module client. The combined HIA image contains
both the GELU numerical correction and the F64 scalar-broadcast correction.

| Population on the combined image | Actual result |
| --- | --- |
| F32 ELU/CELU/GELU | 2,944 / 2,944 |
| Compared semantic fields | 1,403,244 |
| Returned operations / expected exceptions | 2,700 / 244 |
| Native activation sessions / complete frames | 2,944 / 270,972 |
| Checkpoint control observations | 41 / 41 |
| Native state observations | 14 / 14 |
| Module regressions | 16 / 16 |
| SGD regressions | 25 / 25 |
| Integration native sessions / complete frames | 56 / 1,648 |

All native sessions terminate cleanly. The activation capture is followed by
complete saved-frame replay through the same observer, with process creation
disabled during replay. The separate integration checks exact source inputs,
checkpoint observations, regression results and every request/response frame.
The two groups use the same twelve client modules and the same native image:

```text
bytes:  14483456
sha256: ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7
```

The [joint runtime entry](../../tools/current_runtime/gelu_f64_joint_v1/README.md)
reconstructs all 3,858 implementation functions and cold-compiles all 31
units. Its actual ELF census contains 32,490 external relocations under the
original limit of 32,768. The same image separately passes the original
482 F64 L1 numerical cases, seven L1 boundary controls, 173 strict F64 MSE
cases and 64 frozen DAG cases. Those numerical populations retain their
original clients and comparison policies; the current-client integration
above is recorded separately.

The [current activation report](evidence/current-combined.json) and
[integration report](integration/report.json) bind these executions to the
actual client and native bytes. Before the combined image was available,
the same current client also passed all 2,944 cases on the separately
qualified GELU image `daf32067d62a3467f0b78e681526b9a1355aecf7fed3fe5d24b287abcbdb5f6a`.

## Fixed observations and retained history

The original observer covers functional and module calls, parameter handling,
computed parents, dense and strided views, floating-point special values,
three backward traversals, gradient identity, Storage and Version behavior,
input survival, explicit release, module state, warnings and exceptions.
Finite values, infinities and signed zeros compare exact F32 words. NaNs
compare their class under the original frozen policy; complete raw payloads
remain in the observations and wire records. Exception classes compare
exactly, and full diagnostic messages remain available.

No case, reference value or numerical comparison policy changed during the
successive native corrections:

| Historical image | Original exact comparison | Complete replay |
| --- | ---: | ---: |
| Original joint image | 2,872 / 2,944 | 270,972 frames |
| First oneDNN/ATen correction | 2,936 / 2,944 | 270,972 frames |
| Corrected execution-path boundary | 2,944 / 2,944 | 270,972 frames |

The public history verifier actually restored and rechecked all three
populations: 8,832 recorded sessions and 812,916 frames. Failed historical
comparisons reproduce their original failures. The [history replay
report](evidence/history-replay.json) records this offline execution.

The immutable plan contains 1,778,345 bytes with SHA-256
`74ac30544977ef2bc87e1f3e7b2af6b288b00375b72692e7908157da5367c86c`.
The original reference contains 44,973,299 bytes with SHA-256
`0ceb08aa258ecae9767a81bdd14b3f025c691409cb061b67e1e9d0d0783284d7`.
The public runner verifies these complete inputs and the exact original
observer, capture and comparison scripts before use.

## Replay the complete records

Use CPython 3.12 and a new output directory. The frozen checkpoint controls
include interpreter-generated exception messages from CPython 3.12; later
interpreters can change those messages even when the exception class and
frontend code are unchanged. Allow approximately
3 GB of free space for both restored populations and their fresh replay
outputs. No Torch installation or native executable is needed for replay.

The retained [Python 3.14 control comparison](evidence/python314-control-comparison.json)
shows the one changed `AttributeError` message; the identical frontend passes
all 41 controls with the original CPython 3.12 environment.

```sh
python3.12 -I -S -B tests/python_elu_celu_gelu_f32_v1/verify.py \
  --output build/activation-history-replay

python3.12 -I -S -B tests/python_elu_celu_gelu_f32_v1/verify_current.py \
  --frozen build/activation-history-replay/restored/frozen \
  --output build/activation-current-replay
```

`make test-elu-celu-gelu` runs these commands. Set `ELU_CELU_GELU_PYTHON` to
the full path of a CPython 3.12 interpreter if it is not named `python3.12`.
Set
`ELU_CELU_GELU_HISTORY_OUTPUT` and `ELU_CELU_GELU_CURRENT_OUTPUT` to fresh
locations for another run. To restore and validate the original inputs
without running the offline observers, use `verify.py --materialize-only`.

| Retained capsule | Compressed bytes | Restored files / bytes |
| --- | ---: | ---: |
| Original reference, baseline and both native corrections | 10,078,928 | 70,767 / 1,064,434,782 |
| Current activation execution and checkpoint/NN/SGD integration | 3,284,032 | 24,016 / 357,949,710 |

The historical archive is split into five exact parts. Its
[index](evidence/archive.json) pins each part, the joined stream and the
complete file inventory. Its whole-stream SHA-256 is
`6c0d04641c91aed0901e8a935598db4d57ea2ee4b091f90237b26bca03820a4e`.
The [current archive index](evidence/current-archive.json) binds
`current-records.tar.xz`, whose SHA-256 is
`1d0efcf5ee6b38e1a098b8e9ef913716ddc0e6ae2cea4dce46dea1954748893e`.
Both readers reject changed contents, unsafe paths, links and duplicate
members before accepting the restored inventory.

## Execute a fresh native qualification

Build the joint image with the public source entry, then use the unchanged
scientific inputs restored above:

```sh
python3 -I -S -B tools/current_runtime/gelu_f64_joint_v1/build.py \
  --output build/gelu-f64-native

python3 -I -S -B tests/python_elu_celu_gelu_f32_v1/qualify.py \
  --frozen build/activation-history-replay/restored/frozen \
  --bindings bindings/python/heptatorch \
  --native-build build/gelu-f64-native/cold \
  --output build/activation-native-qualification
```

`qualify.py` snapshots all twelve selected client modules, verifies the native
image against its build/source/manifest identities, captures every native
case, performs the original comparison, and replays every captured frame.
It retains all subprocess requests, stdout/stderr, terminal records and
before/after input identities. A numerical failure returns a failing result
without replacing the frozen reference or discarding its captured records.

The implemented activation domain is F32 with out-of-place ELU/CELU calls and
GELU's `none` and `tanh` modes. The existing source capsules document tensor
capacity and layout bounds. Full in-place semantics, unrestricted dtypes and
the complete PyTorch subsystem contracts remain active implementation work.
The explicit joint build is available without promoting the existing default
runtime or changing a full-contract qualification flag.
