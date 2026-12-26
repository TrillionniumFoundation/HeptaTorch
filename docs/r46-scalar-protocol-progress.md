# Scalar protocol corrections: item, length, index and integer conversion

The current binding includes four implemented scalar protocol corrections:

| Method | Product change | Recorded actual validation |
| --- | --- | --- |
| `Tensor.item()` | Raise the pinned PyTorch `RuntimeError` with the actual element count when numel differs from one. | Four original error inputs, eight positive calls, one separate empty contract; five previous errors become zero. |
| `Tensor.__len__()` | Raise `TypeError("len() of a 0-d tensor")` for scalar tensors. | Four original F32 eager method bodies and twelve original assertions pass for both versions; three separate scalar call forms change from failure to success. |

| `Tensor.__index__()` | Accept one-element int64/bool tensors through the native-backed item read; reject other dtypes or sizes with the pinned TypeError. | 101 contract inputs: 43 accepted, 58 refused; 202 original cross-backend comparisons; all 101 missing-protocol failures become zero. |

| `Tensor.__int__()` | Convert one native-backed element to a Python integer; preserve floating unbounded conversion and checked complex-to-int64 errors. | 96 contract inputs in three forms: all 288 calls match; the missing-protocol baseline fails all 288. |

## Integer scalar conversion

The new `__int__` method adds 727 bytes plus one separating newline. It uses the
existing session gate, one element-count observation and the unchanged
`item()` scalar read. Empty and multiple-element tensors raise the pinned
`ValueError`. Floating values use Python's unbounded integer conversion;
complex values follow the checked int64 path, including nonzero imaginary
parts, nonfinite real parts and the exact signed 64-bit boundary. The integral
slot does not inherit the floating slot's requires-grad warning.

The [integer package](../tools/current_runtime/ordinary_tensor_integral_scalar_static_r46_v1/MANIFEST.json)
contains 77 files / 3,046,705 bytes and retains all 96 literal contract inputs
across six exposed dtypes. Each input runs through builtin, bound-method and
unbound-method forms. All 288 candidate observations match the unchanged fixed
reference and original comparison machinery; all 288 missing-protocol baseline
failures remain recorded. These are explicit contract cases, with no claim
that the complete upstream Dynamo or mixed-cast tests ran in this increment.

The baseline and candidate use the same previously identified `5a506b0f...`
HIA image. They record 194 and 1,238 complete protocol frames respectively.
Each actual run has fourteen complete Owner observations, six checks of all
eight live tables and 576 checks of every input descriptor's 84 words. Both
complete streams and all Owner observations match a fresh native process;
all native and replay children terminate cleanly. The Python 3.12 versus 3.14
AST-format discrepancy found in the first packaging attempt is retained with
its full repair; it changed only serialization checks, with no rerun or change
to the numerical observations.

The [canonical application record](r46-current-integral-main-application.json)
binds the exact method insertion to parent
`7181b902b5b688456797871f9536c068b0bf437a`. The independent verifier checks both
the original frozen client and current main, proves the full inverse, and
retains every other source byte and AST node. Existing `item()`, `__len__()`
and `__index__()` methods remain intact. The resulting canonical Tensor is
68,285 bytes, SHA256
`09142936779a66bb710607c339eb84724f3cbaba993233d94b5b5f816fec52aa`.

Run the published recorded-evidence check in a fresh directory:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_integral_scalar_static_r46_v1/replay_local_static.py --output build/integral-contract-records
```

The declared CLI has actually completed with exit code zero. It verifies every
physical file, all 123 logical evidence members, the complete client inverse,
four independent rejection controls and six original process authorities.
The [integer workflow](../.github/workflows/tensor-integral-scalar-r46.yml)
checks this replay and the complete current method under its original
1,200-second / 4-GiB envelope. Shell and both inline Python syntax checks passed;
hosted CI is tracked separately.

## Scalar index protocol

The new `__index__` method is exactly 342 bytes. It holds the existing session
gate, observes metadata, accepts exactly one int64 or bool element, and returns
`int(self.item())`. Every other existing Tensor method and all thirteen other
client files remain byte-identical to the independently verified parent.

The [index package](../tools/current_runtime/ordinary_tensor_index_scalar_contract_static_r46_v1/MANIFEST.json)
contains 75 files, totalling 8,094,310 bytes. Its recorded actual reference uses
the same pinned CPython 3.12.16 / PyTorch 2.15.0+cpu environment with the eleven
original provenance checks. The explicit contract matrix covers all six exposed
dtypes, ranks zero, one, two and four, empty and multiple-element tensors,
accepted integer/boolean singletons, and the exact six operation modes named
`index`, `list`, `range`, `repeat`, `slice`, and `direct` in the fixed catalog. These are
contract-derived cases; no original Dynamo test method was executed.

The missing-protocol baseline fails all 101 cases. The complete candidate
matches all 101, including all 43 accepted and 58 refused cases. The original
`common_utils.TestCase.assertEqual` comparer performs 202 calls across both
versions. The baseline records 204 complete wire frames; the candidate records
434. Each version has 204 complete Owner observations and 101 checks of all
eight live tables and all 84 words of the input descriptor. Every complete wire
stream and every Owner observation is checked again in a fresh process of the
same `5a506b0f...` HIA image; both native children exit cleanly. Separate mock
checks are identified as 70 cases / 187 assertions and are not counted as native
or upstream execution.

The canonical integration applies the original fixed-parent transform first,
then the already published length transform. A second independent check inserts
the same complete index method into current main and proves both routes yield
identical bytes. Removing the new method restores the complete current main;
reversing length restores the original index candidate. The original
fixed-parent transform itself is unchanged. The
[application record](r46-current-index-main-application.json) binds this operation
to parent `509d663406ea70e1b5c103d2190ba601497a0fd3`. The resulting canonical
binding is 67,557 bytes with SHA256
`a2a5ccf27666e80138fbc2fa037232ae04120d52706bf615e1c8d0025431d5f0`.

Run the complete recorded index check with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_index_scalar_contract_static_r46_v1/replay_local_static.py --output build/index-contract-records
```

The declared command has actually completed with exit code zero. It checks the
75-file package, full client inverse, eleven original control inverses, eight
recorded process authorities and all original observations. It performs a static
replay of the recorded evidence. The [index workflow](../.github/workflows/tensor-index-scalar-r46.yml)
also checks the complete current canonical method, under the same declared
1,200-second / 4-GiB CLI envelope. Its shell and both inline Python blocks have
passed syntax checks; hosted CI completion remains a separate result.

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
