# Gradient assignment frontend protocol regressions

The existing public commands return scalar acknowledgements for gradient
assignment (`92`), zeroing (`8`) and retaining (`93`): value `1`, empty payload.
The Tensor wrappers previously ignored those response fields. They now reject
an unexpected value or payload with `ProtocolError`, matching the existing SGD
mutation checks. No opcode, request layout, native status or return value changes.

The tests follow the repository's stdlib unittest pattern in
`tests/runtime_cli/test_build.py`, the no-wire-effect and public gradient lifetime
checks in `tests/native_python_tensor_v1/run_native.py`, and the scalar-versus-
Tensor reference distinction in
`tests/retained_gradient_regression/test_gradient_references.py`.

## Mocked transport tests

```sh
python3 -I -S -B -m unittest discover \
  -s tests/python_grad_assignment_r42_v1 -p test_frontend.py -v
```

These 18 tests use real Tensor wrappers with a mocked NativeSession. They check
20 malformed acknowledgement cases, request shapes, existing invalid-input
exceptions before transport, cross-session and released handles, native status
propagation without retries, `None`, rank-N wrapper reuse and getter validation.
They do not start HIA or validate numerical or native ownership behavior.

Before the wrapper changes, the suite ran 18 tests and failed all 20 malformed
acknowledgement subtests. After the changes, all 18 tests passed.

## Actual native tests

Set both variables to an independently built executable and its verified digest:

```sh
HEPTATORCH_GRAD_TEST_BINARY=/absolute/native/heptatorch \
HEPTATORCH_GRAD_TEST_SHA256=verified_sha256 \
python3 -I -S -B -m unittest discover \
  -s tests/python_grad_assignment_r42_v1 -p test_native.py -v
```

These nine tests use the current `bindings/python` client and real native
processes, without mocks or a Torch dependency. They cover F32/F64
acknowledgements and gradient lifetimes, direct-leaf assignment/clear at ranks 5
and 64, zeroing versus clearing, retained F32 nonleaf gradients, gradient handle
republication, exact status-1 reference refusals and status-2 shape/dtype/self
assignment refusals. Each test checks ownership audit, complete request/response
counts, clean EOF, exit zero, empty cleanup errors and unchanged executable
identity. Temporary wire traces are checked before deletion.

The actual local V24 image tested was
`/tmp/heptatorch-11879-v24-procstat/native/heptatorch`, SHA-256
`0e74f042d3d21aee2a0b9a11c8d7c946cb38bc70cebe7bba796ff814b0b06e50`.
The combined discovery command, using these environment values and no filename
filter, passed all 27 tests: 18 mocked-transport tests and nine real native tests.
Without the binary variable, the native class is explicitly skipped; providing
a binary without its digest is an error rather than a silent skip.

## Scope

Only the three mutation acknowledgement checks in `_tensor.py` change. Existing
`ValueError`/`TypeError`/`ProtocolError` input admission and `NativeError.status`
semantics remain intact. In particular, `grad = None` still sends opcode `92`
with gradient handle zero; it does not query metadata or introduce a host-side
leaf/dtype gate, numerical implementation or no-op fallback.

The rank-N native cases here are direct leaves, not high-rank F64 self-multiply
outputs. The latter's native `gradient_assign` extension is separate work. These
results do not qualify the frozen paired-client distribution or the complete
V24 regression population. No existing fixture, expected result, source pin,
Makefile or main documentation is modified.
