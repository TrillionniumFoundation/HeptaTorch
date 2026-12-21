# `nn.ModuleDict`: ordered module registration

This increment adds `heptatorch.nn.ModuleDict` around the existing tensor
runtime. It accepts mappings and iterables of key/module pairs, registers
children in insertion order, and provides indexing, assignment, deletion,
membership, iteration, `clear`, `pop`, and `update`. `keys`, `items`, and `values`
are live views. Replacing a key retains its position. If an update raises,
entries that were successfully registered earlier remain in the dictionary.

```python
from heptatorch import nn

choices = nn.ModuleDict({"identity": nn.Identity(), "relu": nn.ReLU()})
keys = choices.keys()
choices.update([("sigmoid", nn.Sigmoid())])
assert list(keys) == ["identity", "relu", "sigmoid"]
# output = choices["relu"](input_tensor)
```

Shared modules, parameters and buffers use the existing traversal and
`state_dict` implementation. `None` children retain its registration behavior.
Registration retains the project's **acyclic** contract: direct and indirect
cycles are rejected, including after a successful update prefix. This is an
explicit project boundary, not a claim about PyTorch rejecting cyclic graphs.
`ModuleDict` itself has no `forward` implementation.

The source change adds one class, imports `Mapping`, and adds one `__all__`
entry. All nine existing class ASTs and all ten other binding files remain
unchanged. The new class locally implements the inspected upstream `__dir__`
rule that filters names beginning with a digit. No HIA function, compiler,
resource limit, tensor arithmetic, or gradient implementation changes.

## Actual finite validation

The reference was captured **once**, using PyTorch `2.15.0+cpu`, git revision
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, under the finite-reference lock.
Complete interpreter/module/extension identities, before/after observations,
producer source, and process receipts are preserved. The scope does not
qualify an entire installed distribution.

The final client passed **71 API cases and 8 Tensor cases**, with **11,342 exact
normalized field comparisons and zero differences** against that unchanged
reference. The API cases cover mappings, pair iterables, duplicate keys,
replacement order, `None` children, malformed entries, partial update errors,
live views, invalidated iterators, shared traversal, `dir`, representation and
training state. Exception types and post-error state are compared; inherited
error-message wording is not claimed universally identical.

The eight native sessions cover both F32 and F64: shared parameter and buffer
traversal, state dictionaries, gradients and zeroing, `requires_grad`, training
state, and lifetime after clearing or removing registry entries. All ended
cleanly, with **474 complete request/response frames**. Four separate controls
verify the existing acyclic boundary.

The unchanged native image was
`a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2`
(14,041,088 bytes), associated with source
`60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60`.
The complete build report and source manifest are included as provenance. The
ELF is an external pinned input, not silently included in this capsule or
selected as the default runtime.

### Length-callback correction

After the original 79 cases passed, a source audit found a narrower discrepancy:
for an iterable pair whose length is not two, the fixed upstream function calls
`len(pair)` again while constructing the error message. That second callback
can raise a different exception or return a different value. The initial
implementation omitted it.

Four independent ordinary Python controls execute the complete, unchanged
upstream `ModuleDict.update` function extracted from the pinned `container.py`.
They compare callbacks, subscripts, exact exception/message, object identities
and the retained update prefix. The original implementation passed **1/4**;
the corrected implementation passed **4/4**. These are source-function controls,
not a new Torch capture. The complete baseline failure, successor results,
whole-file inverses and the first 13-file public package are preserved.

The corrected client then ran the same 79 cases on the same native image and
compared against the original reference again. All 79 passed. The final source
is `426408214320cfe0e4c341d021dca2cf9430331a4f6ecd4a9b04e9183ad15f93`
(21,911 bytes), derived from the unchanged `bf93f928…` baseline (19,755 bytes).
The intermediate `f5707bc0…` client (21,883 bytes) remains a historical input.

### Preserved first native attempt

The first eight native sessions contain 436 frames and two `AttributeError`
results: the existing client had no public `Tensor.fill_` method. Those complete
records and the original probe are retained. The probe successor changes only
the native buffer-write adapter to existing opcode **163**, flags **1/1**,
writing the same value `5.0`; its Torch branch still calls `fill_`. The complete
two-edit inverse and all original value, storage and version assertions remain.
This increment does **not** add a public real `Tensor.fill_` method.

## Public recovery and complete record replay

```sh
python3 -I -S -B tools/current_runtime/nn_module_dict_v1/run.py \
  --output /tmp/heptatorch-module-dict-reproduction
```

Use a new output directory. The entry checks every public file and restores
**614 complete original files / 8,323,067 bytes**, including the
first package, its actual reproduction, complete SDKs and original failed
records. It verifies the first package through its unchanged public entry,
checks the final whole source inverse and nine old class ASTs, reproduces the
three old length-control failures with expected exit 1, and verifies all four
corrected controls.

All three native populations are replayed through the original encoder/parser:
**24 sessions / 1,384 frames**, including the two historical `AttributeError`
results. Every request, response and JSONL event is consumed. Both the old and
current 79-case comparisons are repeated. Record readers refuse Torch imports
and tensor subprocess execution. The default entry needs only standard Python;
it performs no new Torch capture or native tensor execution.

Restored files receive new physical identities. Original physical ledgers
remain historical evidence and are not relabeled as the restored files.
The included native capture worker accepts explicit `--bindings`, `--image`,
`--probe`, `--plan`, `--profile` and `--output` arguments for a separately
requested new capture. It verifies all eleven binding pins and the exact image;
existing evidence cannot be transferred to a different image.

The inspected sources are fixed-revision
[`container.py`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/modules/container.py)
and
[`module.py`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/modules/module.py).
Their complete bytes and retrieval SDKs are preserved with the upstream
[LICENSE](LICENSE).

This is finite API and functional validation. It does not promote a default
runtime, qualify source33 or original35, establish a complete installed
distribution, or claim a complete PyTorch rewrite.
