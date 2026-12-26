# Scalar-float protocol and recorded native validation

This package records the additive canonical `Tensor.__float__` implementation.
It reads values through the existing owned HIA `item()` path, converts the returned
Python scalar, reproduces the pinned scalar size and complex conversion errors,
and implements the default once-only requires-grad warning. The warning flag is
consumed before Python warning dispatch and its lock is released before dispatch.

The fixed contract-derived population contains 106 ordinary cases and three
fresh-process warning-as-error cases. It covers float32, float64, int64, bool,
complex64 and complex128, exact scalar bit patterns, scalar/rank1/rank4 inputs,
rank5/rank64 real and integer/boolean inputs, six offset aliases, no-grad mode and
`math.pow`. All 109 baseline cases fail because the old method is absent; all
109 candidate cases match the actual pinned PyTorch reference. The unchanged
original `common_utils.TestCase.assertEqual` makes 218 recorded differential calls.

| Actual run | Cases | Contract failures | Complete frames | Complete Owner observations |
| --- | ---: | ---: | ---: | ---: |
| Before, ordinary | 106 | 106 | 666 | 214 |
| After, ordinary | 106 | 0 | 1,062 | 214 |
| Before, warning-as-error | 3 | 3 | 20 | 8 |
| After, warning-as-error | 3 | 0 | 29 | 8 |

Every complete request/response stream and every original Owner observation is
checked again in a fresh native process. Every conversion preserves all eight
live object tables and all 84 input descriptor words. The same original cold
image has SHA-256 `5a506b0f1858a1d98b72f670c5b19fd42e171c32a07fc1aaa31ce2587bb0a60c`.

From a repository checkout with CPython 3.12 or newer:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_float_protocol_static_r46_v1/replay_local_static.py --output build/float-contract-records
```

Use a fresh output directory. The command performs static and recorded-evidence
verification only. It does not execute Torch, the HIA process, SOURCE admission,
the compiler or the linker. It requires the existing exact
[common_utils.py](../ordinary_tensor_item_error_contract_static_r46_v1/original/common_utils.py)
member named in `DEPENDENCIES.json`; that file is reused without copying the
earlier package.

`LOCK.json` binds every physical member. The evidence bundles preserve complete
binary frames and Owner bytes. Host and process identity strings in text records
use reversible, length-preserving aliases. Their original byte hashes and complete
private copies remain available to the originating job; numeric JSON values are
not rewritten. The package retains the original failed baseline runs and the first offline checker failure. The repair validates the unchanged native no-grad off/read/restore frame triples; no product or actual behavior run is changed.

The reference is the explicitly pinned CPython 3.12.16 / PyTorch 2.15.0+cpu
environment with all eleven original provenance checks. Upstream source and
Dynamo tests are retained at inventory commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; the actual wheel build commit is
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
The cases here are explicit scalar contracts, not full original Dynamo tests.
The `set_warn_always` API, the original seventeen subsystem contracts and full
PyTorch parity remain outside this completed increment.
