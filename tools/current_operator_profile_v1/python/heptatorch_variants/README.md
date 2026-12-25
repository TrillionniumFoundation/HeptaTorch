# Explicit I64 Heaviside client variant

This optional installation adds `Tensor.heaviside(values)` and
`heptatorch.heaviside(input, values)` to the verified
`operator-inputs-gc-775ed` source profile. Its explicit client variant name is
`i64-heaviside-v1`.

The source profile continues to select the same native binary and the same two
complete cold-build receipts. The variant changes three Python files by three
complete literal insertions (789 bytes). The other eleven client files retain
their original complete bytes. All fourteen files are imported together under
one fresh private package name.

## Install after the base profile

First build and install the base profile with the existing
`tools/current_operator_profile_v1/build.py` and `install_python.py` entry points.
Then create a separate variant installation:

```sh
python3.12 -B tools/current_operator_profile_v1/install_heaviside.py \
  --base-installation /absolute/path/to/base-installation \
  --output /absolute/path/to/heaviside-installation
```

The optional `--repository` selects the checkout containing the fixed variant
programs, the complete client delta, and the three changed client files. It
defaults to the repository containing this installation script. The optional
`--source-profile` and `--client-variant` accept only the two names above.

The installer writes two facade modules, fourteen client files,
`VARIANT.json`, and one complete `base-profile-readback.json` into the fresh
output directory. It reads the existing source/build tree in place. It does not
copy or rebuild the original source71 tree, the two native output trees, or the
base producer's dependency tree.

Keep the base installation, its source repository, its profile output, its
retained checkout, and the variant source repository at their recorded absolute
paths. The base producer's complete reader reopens all of these required
original artifacts. Moving them requires a new valid base installation and
then a new variant installation. This is an explicit local installation, not a
self-contained relocatable wheel.

## Open the installed variant

Make the separate installation root available to Python. The facade is named
`heptatorch_variants`; it does not replace the default `heptatorch` package.

```python
import sys
sys.path.insert(0, "/absolute/path/to/heaviside-installation")

from heptatorch_variants import open_variant

with open_variant(
    "/absolute/path/to/heaviside-installation",
    source_profile="operator-inputs-gc-775ed",
    client_variant="i64-heaviside-v1",
) as variant:
    ht = variant.api
    with variant.session(trace_directory="/absolute/path/to/fresh-trace") as session:
        left = session.tensor([-1, 0, 1], dtype=ht.int64)
        values = session.tensor([7, 8, 9], dtype=ht.int64)
        method_result = left.heaviside(values)
        function_result = ht.heaviside(input=left, values=values)
        print(method_result.tolist())
        print(function_result.tolist())
        function_result.release()
        method_result.release()
        values.release()
        left.release()
```

Both entries use the existing HIA opcode150/version1/action7 through the
original I64 binary transport. This client variant accepts two untracked I64
Tensor operands from the same TensorSession. It retains the existing handle,
dtype, autograd, shape, and native error checks. Scalar values, an `out`
argument, and other dtypes are not exposed by these new public entries.

The factory has the same signature as the base profile:

```text
variant.session(
    *,
    timeout=120,
    trace_directory=None,
    deterministic_algorithms=False,
    fill_uninitialized_memory=True,
)
```

It returns the original `TensorSession` and forces both the complete reader's
native binary path and its `expected_sha256`. Callers cannot supply another
binary through this factory. `.api`, `.binary`, `.qualification`, and
`.profile` retain the base interface; `.source_profile` and
`.client_variant` explicitly identify the two separate choices.

Sessions created by the factory close or abort through the original session
implementation before the private client modules are removed. When a body
exception occurs it remains the primary exception; cleanup failures are
retained as notes by the original factory implementation.

## Complete readback

```python
from heptatorch_variants import read_variant

complete = read_variant(
    "/absolute/path/to/heaviside-installation",
    source_profile="operator-inputs-gc-775ed",
    client_variant="i64-heaviside-v1",
)
```

This invokes the unchanged fixed base reader, compares its entire current
readback with the saved complete readback, replays all three whole-file client
deltas and their inverses, and reads every installed client file. It returns a
stable JSON-native result with the actual binary identity, all fourteen client
identities, complete delta facts, and the full original source-profile
readback. It starts no native session.

The original base client's fourteen-file constant is never retargeted. The
variant is checked against its own fixed complete delta before using the
unchanged importer and session factory. Its method and function are checked by
an actual import during installation; installation does not execute HIA.

## Finite SOURCE and functional validation

The existing nineteen Heaviside SOURCE controls can be executed through:

```sh
python3.12 -I -S -B tools/current_operator_profile_v1/heaviside_variant_source.py \
  --repository /absolute/path/to/source-repository \
  --output /absolute/path/to/fresh-source-output
```

This entry verifies the complete original and changed files, executes all
three forward and inverse transformations, and calls the unchanged nineteen
controls against the actual imported fourteen-file clients. Their recorder
observes public method/function routing and exact refusals; it does not compute
tensor values or run HIA or Torch. The complete report preserves that boundary.

The separate finite native exercise uses this installed variant factory with
the fixed fifty-two Heaviside reference cases. Its method/function calls,
native shape refusals, continuation, transport, and Owner results must be
observed in an actual job. The implementation and static review in this
package do not assert that such an execution has completed.

The complete source-profile qualification is retained inside
`qualification.source_profile_qualification`. Variant numerical and full
PyTorch qualification remain false. Existing build or test results are not
promoted into a numerical result for this new client variant.
