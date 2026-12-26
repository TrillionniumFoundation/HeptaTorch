# Scalar protocol corrections: item and length

The current binding includes two completed scalar protocol corrections:

| Method | Product change | Recorded actual validation |
| --- | --- | --- |
| `Tensor.item()` | Raise the pinned PyTorch `RuntimeError` with the actual element count when numel differs from one. | Four original error inputs, eight positive calls, one separate empty contract; five previous errors become zero. |
| `Tensor.__len__()` | Raise `TypeError("len() of a 0-d tensor")` for scalar tensors. | Four original F32 eager method bodies and twelve original assertions pass for both versions; three separate scalar call forms change from failure to success. |

## Length correction

The only product edit is the exception text inside the complete 166-byte length
method. Its replacement is 149 bytes. The shape lookup, scalar branch, exception
class and non-scalar result stay identical. The previous item correction is
retained. The canonical binding changes from 67,232 bytes
(`a69c2d8fcf73dd513a4b5834eff07bfcad133946843645ab87ae06b56611eea5`)
to 67,215 bytes
(`6773f87d7e8b4e9035f5e3139870ea3fb7f983e689200867db3e80d12a61e85e`).

The complete [length evidence package](../tools/current_runtime/ordinary_tensor_len_error_contract_static_r46_v1/MANIFEST.json)
contains 76 physical files, totalling 3,676,333 bytes. The original eager methods
come from the fixed PyTorch inventory commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The actual reference uses the
explicitly pinned CPython 3.12.16 / PyTorch 2.15.0+cpu environment and all eleven
original provenance predicates. The recorded wheel build commit remains
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the source-equivalence evidence
is retained separately from Git identity.

The original methods are `test_len_3d`, `test_len_empty`,
`test_len_large_batch`, and `test_len_different_dtypes`.
Their complete bodies run in the recorded eager selection with three original
assertions per method. The package records the exact method selection and actual
input bytes. The scalar builtin, bound-method and unbound-method checks are
explicit contract-derived cases. Dynamo decorators, compilation, setUp and
tearDown were not executed.

Both actual native versions use the same 16,433,152-byte HIA image
`5a506b0f1858a1d98b72f670c5b19fd42e171c32a07fc1aaa31ce2587bb0a60c`.
Each run records 47 complete request/response frames, seventeen complete Owner
observations, and seven checks of all eight live tables plus all 84 words of the
input descriptor. Each complete stream and every original Owner observation
matches a fresh native-process replay; both children exit cleanly with no stderr.
The baseline's three scalar contract failures remain part of the evidence.

## Reproduce the recorded checks

With CPython 3.12 or newer and a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_len_error_contract_static_r46_v1/replay_local_static.py --output build/len-contract-records
```

This command verifies the complete published package, both complete client
inverses, the canonical-main inverse, four verifier rejection controls, all
recorded frames, complete Owner states and the eight original process
authorities. It replays recorded evidence without starting Torch, the native
executable, SOURCE admission, the compiler or the linker. The declared command
has actually completed with exit code zero.

The [workflow](../.github/workflows/tensor-len-error-contract-r46.yml) runs this
offline command and verifies the complete current canonical length method. Its
shell and both inline Python blocks have passed syntax checks. Hosted workflow
completion is recorded separately when GitHub reports a terminal result.

## Integration boundary

The actual native length runs qualify the complete frozen v5/v6 clients named in
the package. Canonical main receives only the same exact length-method edit; an
independent whole-file verifier proves the full inverse and preservation of every
other byte. The [canonical application record](r46-current-len-main-application.json)
binds that operation to parent `adeaab4c17ebe6afe4b66e47a68a8990650ff8aa`.

SOURCE82, all HIA units, the native executable and the other thirteen client
files are unchanged by this correction. The current96 assembly and its frozen
clients remain explicitly versioned. This increment does not close the original
seventeen subsystem contracts or claim complete PyTorch parity.
