# Rank-N I64 public comparisons

This independent candidate adds `eq`, `ne`, `lt`, `le`, `gt` and `ge` as public functions, Tensor methods and Python comparison operators. It starts from the already published rank-N arithmetic Tensor source `23277048db2571aef9cbadeb252552b9c654dbb6` and the other thirteen fixed current client modules. It does not change the frozen eight-operation I64 execution workflow.

## Concrete gap and implementation

The original complete client has none of the six public functions, named Tensor methods or comparison dunders. Python therefore gives Tensor equality its object-identity fallback, and ordering between two Tensor instances is unsupported. The current HIA already has a complete opcode 153 implementation.

| Public operation | Protocol version | Action | Inputs | Output |
| --- | --- | --- | --- | --- |
| eq / == | 1 | 1 | Two untracked int64 Tensors in one session | New Bool Tensor |
| ne / != | 1 | 2 | Same domain | New Bool Tensor |
| lt / < | 1 | 3 | Same domain | New Bool Tensor |
| le / <= | 1 | 4 | Same domain | New Bool Tensor |
| gt / > | 1 | 5 | Same domain | New Bool Tensor |
| ge / >= | 1 | 6 | Same domain | New Bool Tensor |

All routes reuse the original `Tensor._i64_binary`. Its original handle/session checks, dtype and grad checks, locked command submission, protocol version, error propagation and `rankn=True` wrapping remain byte-for-byte unchanged. The existing `_rankn.metadata`, values reader and Tensor `__bool__` are unchanged. Low-rank inputs and rank-N inputs use the same existing comparator, which produces Bool dtype 1, width 1.

The only changes are four complete insertions in three Python files: six methods, six operators with an explicit hash declaration, six functions, and six exports. All original callable bodies remain intact; the other eleven complete files are identical. The delta includes whole before/after identities for all fourteen files, full literals, exact offsets and complete forward/inverse reconstruction.

## Equality and hashing

Defining `__eq__` would otherwise make Python set `__hash__ = None`. This candidate explicitly keeps `__hash__ = object.__hash__`, the client's existing identity-hash implementation. Its SOURCE control actually calls `hash(Tensor)`, uses same-object dictionary and set lookup, and checks weak references and the existing integer-keyed WeakValueDictionary registry. A mutation removing the declaration must reach Python's real unhashable-Tensor TypeError.

This preserves identity hashing, not a general value-based equality contract for Python containers. Comparing two admitted Tensors now returns a Bool Tensor. Unsupported non-Tensor operator operands return `NotImplemented`, so Python performs its normal reflected dispatch or equality fallback. The named functions and methods require Tensor operands. Scalar comparisons, mixed dtypes, floating-point comparison, autograd, in-place forms, `out=`, exact PyTorch error text and full PyTorch compatibility are outside this candidate.

## Executable SOURCE validation

`apply_client.py` loads all fixed original source bytes, verifies and replays all four insertions, imports the complete fourteen-module packages under isolated names, and writes the complete final client14 plus `report.json`. It validates:

- All 396 earlier eight-operation SOURCE controls before and after, including 70 successful routes.
- All 101 published rank-N arithmetic controls before and after.
- The actual original missing comparison entries and object-equality/hash behavior.
- 469 new controls: 138 exact route calls, 258 refusals, 66 Python fallback/dispatch observations, six full Bool metadata/bytes/list readbacks, and one grouped identity-hash check.
- Ten concrete candidate mutations, including wrong opcode/action/version/orientation, a comparison incorrectly converted to Python bool, missing dtype/grad checks, wrong result domain, lost hashing, and a missing export.
- All original callable bodies and property accessor identities, with exactly eighteen new comparison callables.

SOURCE responses use an explicit fake native transport only to test real imported client control flow. The Bool reply is synthetic `0001`; it is not numerical comparison evidence. No Torch is imported and no HIA process runs.

Run in an isolated CPython 3.12 process from the fixed checkout:

```sh
/usr/bin/python3.12 -I -S -B \
  "$ROOT/continuation/i64_rankn_comparison_client_v1/apply_client.py" \
  --repository "$ROOT" \
  --input "$ROOT/continuation/i64_rankn_comparison_client_v1/input.json" \
  --input-sha256 0a191f8c88969b72a93f93b332fcfd5d62300e8465c6a114bde15ad274f66e17 \
  --output "$FRESH_OUTPUT"
```

`FRESH_OUTPUT` must not exist, its parent must exist, and it must be outside the checkout. The caller must preserve complete stdout, stderr, exit status and the full output directory on success or failure. This package supplies a runnable SOURCE entry; it adds no new workflow or queue probe. The root coordinator can invoke it in the next explicit combined SOURCE workflow.

Library API:

```python
final14, source = derive_comparison_client(A, custody, repository, fixed_input, before14)
```

`before14` is the exact published rank-N arithmetic fourteen-file mapping of bytes. This API intentionally checks the whole original manifest. To combine later independent scalar/unary/comparison additions, the coordinator must compose the separate literal insertions against their common original files and validate the resulting combined behavior; it must not pretend a differently modified input is this standalone before manifest.

## Existing native and upstream evidence

`existing-source-contract.json` retains the complete six original HIA comparison bodies at exact offsets in the two whole original source units, plus all six comparison kernels from the fixed upstream `BinaryOpsKernel.cpp`. The apply entry reads these whole files and checks the complete boundaries again. The old raw protocol qualifier and reference are retained as source evidence only; their runtime is not invoked by this package.

The target source commit is `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The existing legacy reference program identifies Torch `2.15.0+cpu`, build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. These are recorded separately and are not asserted to be the same version.

No HIA code, source70 geometry, native image, Owner protocol, limits or existing comparison arithmetic changes here. Real public-client native comparison and fixed Torch comparison are still required before granting current numerical qualification. Prior raw protocol results do not transfer that qualification to these new public entry points.

## Status

The immutable candidate and its hosted full-byte replay are ready for independent review. CPython SOURCE execution, current native comparison and current Torch comparison remain pending. Hosted JavaScript checks verify source identities, complete derivations and fixed interfaces; they do not execute the Python or HIA program.
