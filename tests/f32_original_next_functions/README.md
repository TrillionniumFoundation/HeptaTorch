# Original upstream next_functions test

This package prepares one complete upstream method: `TestAutograd.test_next_functions` from the fixed PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The full original file, its 792-byte method, original class metadata and teardown are included. The method has nine assertions and is not edited or parameterized.

**The backend test has not been run.** Source, cold-build, image, client-root and reference-interpreter execution bindings are absent. Static preparation checks do not count as a passed upstream test. This package adds no compiler, source-admission or cold-build command.

## What the original method checks

The original method creates two `torch.randn(5, 5, requires_grad=True)` inputs and computes `a = x + y`, then `b = a + 5`. Its nine original assertions cover:

| Original assertion group | Count |
| --- | ---: |
| The first Add has a non-null grad_fn | 1 |
| Each Add has two next_functions slots | 2 |
| Both leaf parents are actual backend AccumulateGrad instances | 2 |
| Both leaf edge indices equal zero | 2 |
| The first parent of the second Add is the same wrapper as a.grad_fn | 1 |
| The constant parent slot is None | 1 |

This is a **generic Add graph-structure test**. It has no mean operation and provides no MeanBackward0/1, mean numerical, gradient, saved-metadata, `AccumulateGrad.variable`, garbage-collection, version-transition or native-random-generator qualification. Passing it must not be entered as a Mean graph score.

## Original reference and assertions

The reference runs the actual original `common_utils.TestCase`, its original `setUp` and seed 1234, the unchanged original method, and the original `TestAutograd.tearDown`. No original dtype or device argument is added. Both factory results must actually have the original CPU/F32 defaults, shape 5 by 5 and requires_grad=True; a different reference environment is rejected.

The strict pinned-reference custody and original oracle framework are reused. All eleven provenance checks, fixed interpreter content, actual installed framework files, original expecttest 0.3.0, original comparison defaults, CPU environment, full supervised streams and cleanup checks remain required. There is no unverified-reference mode.

The two actual original random draws are captured with their full raw F32 bytes, metadata, source lines and before/after RNG states. The native phase imports those exact values through the source-bound public `TensorSession.from_bytes`; it does not synthesize test inputs or claim to implement the original random generator.

Five identity/type assertions execute the same inherited stdlib `unittest.TestCase` implementations on actual native Tensor/Node objects. The reference verifies that these are also the methods inherited by the original upstream class. Their complete source and the entire interpreter-side unittest module identity are compared across phases. Four original integer `assertEqual` calls are recorded and subsequently evaluated by the real original `common_utils.TestCase.assertEqual`, with all original defaults. No identity predicate or expected graph is substituted.

The profiler records only primitive values, type names and source locations. It does not retain a Tensor, Node, frame, or class reference.

## Actual native API

The original method runs on actual source-bound Tensor objects. Their Add operator, `grad_fn` and `next_functions` implementations are not replaced. The transport namespace's `torch._C._functions.AccumulateGrad` is an alias to the real bound client's `heptatorch._tensor.AccumulateGrad` class; the test entry defines no Tensor or Node class and builds no Python graph.

A future client must provide the real owned graph interfaces and logical parent slots. A missing API, unsupported graph ABI, wrong parent count, absent None slot, wrong type, or wrong wrapper identity fails the whole test. Lifecycle fixes to the implementation must be completed and source/cold-bound before execution; this package does not turn a static proposal into a completed image.

The exact original Owner collector, all eight tables and full request/response frame replay are retained. An explicit Tensor-only cleanup ledger balances public handles after the method returns; all four original Tensor locals remain live to that return in the original method. No Node cache is added. The ledger and cleanup audit are execution safeguards, not an upstream GC/lifetime test. Cleanup, Owner or replay failure makes the result fail even if earlier assertions ran.

## Static validation

From the repository root, with a fresh output file outside the repository:

```sh
python3 -I -B -S tests/f32_original_next_functions/check_static.py --output "$STATIC_REPORT"
```

This reads all package and framework bytes, checks Python syntax without importing Torch or a native client, checks the full method and class-selection inverse, and rejects all fifteen incomplete combinations of the four actual file bindings before bound-file I/O. It does not execute the original test, random draws, Tensor operations or assertions on a fabricated graph.

`PACKAGE_FILES.json` lists every other member and has no self-reference. The six framework files named by `FIXED_INPUTS.json` must already exist at their fixed repository-relative locations. The original20 mean-gradient package is not changed.

## Future explicit binding and execution

Only after a real completed source, its matching successful cold65 report, the exact source's fourteen client files, and the fixed reference environment exist, a reviewer may bind them:

```sh
python3 -B tests/f32_original_next_functions/bind_request.py \
  --source "$SOURCE_PROOF" --cold "$COLD_REPORT" \
  --client-root "$CLIENT_ROOT" --reference-python "$REFERENCE_PYTHON" \
  --output "$REQUEST_OUTSIDE_REPOSITORY"
```

The binder runs the complete original source/cold/image/client checks. It derives the native image from the successful cold report, verifies `K.source` against the exact source report, reads all 82 source files and 14 client files, retains all fourteen original limits and 64+1 cold gates, and writes a fresh request outside the repository. It does not execute any test. An absent binding is rejected; `UNBOUND_INPUTS.json` is documentation and cannot run.

A separately authorized future execution may then use:

```sh
"$REFERENCE_PYTHON" -B tests/f32_original_next_functions/run.py \
  --request "$REQUEST_OUTSIDE_REPOSITORY" --output "$FRESH_RESULT_OUTSIDE_REPOSITORY"
```

It runs strict reference capture, native observation/full replay, then strict reference re-capture and comparison. The three existing child budgets are 300 seconds each, with a 10-second native exchange budget. These are child budgets, not an outer launch authorization. A future outer launch must be reviewed separately; no old preparation-only 600-second budget is inherited.

Every phase must finish with complete stdout/stderr and cleanup. Reference capture is repeated from the original setup in the comparison phase and must reproduce both complete random inputs and all nine observed assertions. A failure or exception records zero completed original assertions in the final result. Extra transport and cross-backend checks do not add to the nine upstream assertions.

## Provenance and licensing

The original PyTorch sources are accompanied by the fixed upstream LICENSE. The original expecttest sources, license and dependency provenance are preserved byte-for-byte. Package metadata uses relative paths. Private workspace identities and preparation logs are not needed to run the public entry and are not embedded in its metadata.
