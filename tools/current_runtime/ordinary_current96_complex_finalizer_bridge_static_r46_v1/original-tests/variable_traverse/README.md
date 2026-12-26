# Original variable traversal GC method

This entry preserves the complete `TestAutograd.test_variable_traverse` method from
PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.
The full original `test_autograd.py` file, the 601-byte method, its class metadata,
and original teardown remain in the package.

The method creates an input and two views. Its nested helper places the intermediate
Tensor in an unreachable self-referencing list. The original `gc.collect()`
then collects that cycle before the downstream view performs backward with a second
original random input. The original method contains no `self.assert*` calls.
A successful run must execute the whole method, complete the original Owner checks,
and reproduce the full native protocol trace.

## Execution status

The checked-in entry is prepared and unbound. It contains no actual source result,
cold build result, native image, original reference interpreter path, or test result.
Static validation does not count as execution of the original GC test. The complete
PyTorch replacement registry is unaffected by publishing this entry.

## Original selection

The original outer method and nested `get_out_and_unrefed_cycle` helper are compiled
without rewriting any statement, argument, reference cycle, collection, view or
backward call. Reference runs inherit the pinned original
`torch.testing._internal.common_utils.TestCase`, its seed 1234 setup,
hardware classification, teardown and cleanup. The original default dtype and device
are observed; this entry requires their actual CPU F32 values and does not override
them.

Both actual original `torch.randn` calls run in the reference process. Their complete
bytes, layout, grad flags, arguments, source locations and before/after RNG states
are recorded. The native process imports those same input and gradient seed bytes.
This tests graph ownership and backward through the original views; it does not
qualify a native random-number generator.

## Native lifetime observation

The native process uses source-bound `Tensor.view`, `Tensor.backward` and actual
native Tensor finalizers. It keeps no strong Tensor or Node cleanup collection,
does not replace wrapping/view/backward methods, and does not insert manual Tensor
releases or additional GC calls. The original method's own references and the
actual backend determine when native resources are released.

The observer records primitive source-line events only. It retains no Tensor,
Node, bound operation, or frame between profile callbacks. The original Owner
collector retains raw handles and checks all eight tables after the method.
All native request and response bytes are replayed against the same actual image.

This method covers collection of an intermediate Tensor cycle with a still-live
downstream graph. It does not exercise a mean operation, saved mean metadata,
all Node-wrapper identity contracts, hook cycles, custom autograd Functions or
`torch._C._WeakTensorRef`. These remain separate tests.

## Required completed inputs

`bind_request.py` requires all four actual inputs before any bound-file read:

- The complete successful source report with all 82 source files and 14 clients.
- The matching complete cold report with 64 compiler children and one linker child.
- The actual source-bound client directory.
- The fixed original reference interpreter.

The native ELF is taken from that cold report. Its complete content is checked
under the original 16 MiB image limit. All fourteen compiler, object, image and
stack limits remain unchanged. The original reference custody, supervisor,
dependency, Torch module files and Owner implementations retain their complete
content identities. Unbound inputs are rejected before execution.

## Commands

Run from the repository root, with a fresh output directory outside the repository:

```bash
python3 -B tests/f32_original_variable_traverse/check_static.py \
  --output /absolute/outside/static.json

python3 -B tests/f32_original_variable_traverse/bind_request.py \
  --source /absolute/actual/SOURCE_PROOF.json \
  --cold /absolute/actual/cold/REPORT.json \
  --client-root /absolute/actual/client14 \
  --reference-python /absolute/fixed/reference/python \
  --output /absolute/outside/BOUND_REQUEST.json

python3 -B tests/f32_original_variable_traverse/run.py \
  --request /absolute/outside/BOUND_REQUEST.json \
  --output /absolute/outside/execution
```

The three supervised stages are original reference execution, native execution,
and an independently repeated original reference execution with complete trace
comparison. Each child retains its original 300-second budget and the native
transport retains its 10-second exchange budget. An outer execution allocation
must be selected separately before an actual run.

Every child stream, exit status, owner result and replay is retained. A process
failure, incomplete output, changed input, missing original operation, Owner
failure, or differing replay produces a failed result. The original method has
zero explicit assertions; the two transport comparisons are reported separately.
