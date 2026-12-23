# Live-client gradient-mode integration

This qualification covers thread-local gradient-mode control, the native
request boundary and the explicitly tested native operations. The independent
35-test gradient-assignment gate retains its SavedVersion tests.

## Production boundary

The control-state module is byte-identical to `_grad_mode.py` in the qualified
V24 thirteen-module paired client.
Its public exports are `no_grad`, `enable_grad`, `set_grad_enabled` and
`is_grad_enabled`. Existing exports, including `split`, `chunk` and
`tensor_split`, remain present.

`NativeSession.request` validates and encodes the user frame first. Under
`no_grad`, an outer reentrant transport lock encloses a mode-disable frame,
the unchanged user frame and a mode-enable frame in `finally`. Separate
control frames preserve payload offsets and request-local result references.
A native refusal restores enabled mode before propagating the original error.
A transport abort does not send another frame to the closed session. Malformed
control acknowledgements abort the session without retries. `exchange` remains
an explicit raw-wire API, not a second gradient-mode controller.

The bounded `Tensor.fill_` change uses native opcode `201` for no-grad real and
integral fills, with a scalar success acknowledgement. Enabled legacy fills
retain opcode `163` and their public-handle acknowledgement; complex fill keeps
its existing native route. Enabled tracked fills retain their previous refusal.
This patch does not add enabled-mode differentiable fill, alter backward, change
gradient assignment, replace the whole Tensor client or calculate Tensor values
in Python. Python only maintains control state and encodes scalar wire values.

Frozen production SHA-256 identities:

| File | SHA-256 |
| --- | --- |
| `_grad_mode.py` | `a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc` |
| `__init__.py` | `05ca537c80a4ec32bd4248875729cf5ecba421c3195a451ca43cdbc113afe4dc` |
| `_native.py` | `8cc607fe1061fb95ff884c888104298b07a65a82f6b7983a0742b05b0a9a9092` |
| `_tensor.py` | `1d6ab54c46a3c500eb199066d598141c3e8697a13ff57b237314ef026fce1bbf` |

The unchanged selfmul test SHA-256 is
`9ee502bac99987630acb864d2e62a46b03ff771c4a4fdaeb165890b89e1e7838`.

## Run the 34-test integration gate

From the repository root, set `R42_STATE` to the absolute output of the
[retained-gradient entry](../../tools/current_runtime/rankn_selfmul_grad_none_r42_v1/README.md):

```sh
HEPTATORCH_GRAD_TEST_BINARY="$R42_STATE/native/heptatorch" \
HEPTATORCH_GRAD_TEST_SHA256=44f85bdfef50ba0cb8015b286caeb0e7038b2c7f6c01bbae3fbc5caf3ffb2e40 \
python3 -I -S -B -m unittest discover -s tests/python_grad_mode_r42_v1 -v
```

The actual query-image execution passed all 34 tests:

| Population | Tests | Execution |
| --- | ---: | --- |
| `test_control.py` | 12 | Python control state only; no native process |
| `test_protocol.py` | 12 | Real encoding/locking with mocked exchange; not native validation |
| `test_native.py` | 10 | Actual HIA image with the repository live client; no mocks |

Control tests cover nesting, exceptions, direct mode changes, type admission,
both decorator forms, recursive calls, generator send/throw/close, metadata
preservation, class-decoration warnings and thread isolation.

Protocol tests cover exact packet preservation, no control traffic for invalid
encoding, restoration on native refusal, disable rejection, fail-closed control
acknowledgements, transport aborts, exclusion of other threads for the entire
transaction and Tensor-gate-before-transport-lock ordering. Legacy handle
acknowledgements and no-grad scalar acknowledgements are checked separately.

Native tests cover supported low-rank F32/F64 **clone** graph disabling and
re-enabling, explicit `requires_grad=True` factory exceptions, real refusal
recovery, tracked fill and SavedVersion refusal, rank-5/64 F64 fill, all six live
fill dtypes, shared-session threads and the real reentrant transport lock.
The additional SavedVersion check uses F32 rank 1 and F64 rank 5; the unchanged
public suite continues to cover F64 ranks 5 and 64, including retained-gradient
updates on failure. No whole-state rollback assumption is substituted for that
behavior. Real native sessions check ownership audit, matching frame counts,
clean EOF, exit zero, empty cleanup errors and unchanged executable identity.

Without the binary variable, the ten-test native class is explicitly skipped;
the 24 control/protocol tests still run. A configured binary without a digest is
an error. A missing image is not counted as native success. The inherited
generator `throw(type, exc, tb)` path emits a Python DeprecationWarning on this
interpreter; its behavior tests pass and the qualified module remains unchanged.

## Separate arithmetic diagnostics: failures are retained

The first exploratory native run used low-rank F64 addition and self-multiply.
It exposed two failed expectations and one error. Independent probes identified
the admitted clone/relu/exp/sum mode paths; the integration gate uses clone as its
explicit supported graph-construction operation. F64 arithmetic gaps are not
relabelled as successes or repaired in this frontend patch.

`diagnose_f64_arithmetic.py` preserves executable failing controls outside the
`test_*.py` integration population. Run it explicitly with the same environment:

```sh
HEPTATORCH_GRAD_TEST_BINARY="$R42_STATE/native/heptatorch" \
HEPTATORCH_GRAD_TEST_SHA256=44f85bdfef50ba0cb8015b286caeb0e7038b2c7f6c01bbae3fbc5caf3ffb2e40 \
python3 -I -S -B tests/python_grad_mode_r42_v1/diagnose_f64_arithmetic.py -v
```

Actual result on the query image: **3 tests, 2 failures and 2 subcase errors**.

| Low-rank F64 operation | Actual failure |
| --- | --- |
| Addition in `no_grad` | Result still has `requires_grad=True` |
| Negation in `no_grad` | Result still has `requires_grad=True` |
| Self-multiply in `no_grad` | Native status 7 |
| Self-multiply with gradients enabled | Response is not a public Tensor handle |

There are no `expectedFailure` markers or fallbacks in these diagnostics.
High-rank no-grad self-multiply and live-view-sibling admission are separate
native domains outside this query-image qualification. This
directory does not modify an old fixture, expected result or pin, and its
diagnostics do not change the public entry's existing 35-test count.
