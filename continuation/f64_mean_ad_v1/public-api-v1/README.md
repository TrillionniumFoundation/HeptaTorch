# Public global F64 mean

The candidate adds public `Tensor.mean()` and installed-package `mean(input)` for the bounded global F64 operation. F64 accepts `dim=None, keepdim=False`. Other F64 dimension forms and `keepdim=True` raise explicit `NotImplementedError`; dtype/out keywords remain unsupported by the public signatures.

## Source composition

The complete execution baseline is 88912239. Its current `Runtime._load` remains byte-identical. The seven existing edits from fixed F32 candidate 2cc3dccb are applied by complete source, followed by five public-mean edits. Inherited F32 sum and multi-axis mean bodies remain exact. Removing the added F64 dispatch recovers the complete original F32 mean method. All 161 original execution methods other than the two inherited sum replacements remain exact.

The F64 helper sends the actual `(4, 8, handle)` command and adopts its result. It verifies dtype, scalar geometry, requires_grad/leaf state, independent Storage/Version, initial Version zero, and unchanged complete input metadata. Only the existing F64 training flag is set, from verified result metadata. Getter reference ownership is unchanged. Failed committed postconditions keep the original broken-runtime semantics and preserve the primary exception during cleanup.

The separate Public11 candidate adds dim, ndimension, ndim, element_size, itemsize, nbytes, storage_offset, transpose, swapaxes, swapdims and t. These eleven methods are absent from both baseline889 and this candidate. No Public11 merge or qualification is claimed. Their complete method identities and exact overlap comparison are recorded in saved-source-replay.json.

## Actual installation requirements

The two authorized functional replacements are `heptatorch/tensors.py` and `heptatorch/__init__.py`. The initializer derives from the real 448-byte P23 package source; its import and export lists each add mean. The repository-root values-only initializer is not substituted.

The preserved current admission method still binds the earlier 4011 image. Tracked F64 execution requires a separately derived and completely verified 4012 Runtime-loading component. This package does not change an existing qualifier, bypass admission or transfer old numerical qualification.

The existing loader constructs a package and executes values/tensors, but does not execute its initializer. After explicitly admitting both changed package files, the consumer calls:

```python
package = binding.execute_public_initializer(
    base, tensors, namespace, initializer_pin, binding_report)
```

The helper executes the complete fixed initializer, rechecks complete bytes and original physical identity, verifies the real exported functions/classes, and extends the caller's mutable cleanup namespace in finally. It never assigns a mean alias manually. The unchanged nn/optim imports, all original copy members and the real original qualified values path remain obligations of the complete copy and private-boundary guards.

## Executable public test entry

The test modules add no numerical model, wire command, metadata override or Tensor/Runtime method. For each call form (`tensor` and `functional`), instantiate the supplied API subclass using the real original NativeAPI or TorchAPI base. Native requires the package returned by complete initializer execution. Call:

```python
report = public_suite.run_suite(
    api, public_plan, unchanged_AD_suite_module, unchanged_AD_plan)
```

Each invocation runs four additional F32 public routing cases, ten native-only public argument/lifetime refusals, then the complete unchanged 71-case AD suite. The original suite and comparator execute as full original functions. Their complete reports remain nested in public progress, with all original observations/errors intact. Public prelude tensors are closed before the original suite's single final empty-Owner proof.

Every public pure-refusal control compares the entire original `checkpoint["owner"]` dictionary before and after the call. The unchanged original adapter supplies exactly `pointer`, `length`, `live` and `identity`; the identity describes all Owner bytes. Evidence paths and journal records remain outside that dictionary. The pointer participates in the refusal invariant.

Each native invocation therefore has 75 paired observations, 24 native controls and one original empty proof. Both call forms on both cold images use four fresh Runtime processes and two fresh fixed-Torch processes: 300 strict comparisons, 96 controls and four empty proofs. The original 600-second child bound, fixed private reference preparation and complete raw retention remain required.

The public comparator retains every comparison and returns FAIL on mismatch. The caller must save the full comparison report before rejecting FAIL. Finite, infinity, signed-zero and metadata comparisons remain exact. Only the existing NaN class projection is reused; all original payloads remain in observations. Unsupported native API arguments are scope checks, not claims that PyTorch rejects them.

## Verification boundary

`deriveF64MeanPublicAPI(I, B, H)` consumes the five complete source files named in fixed-input.json. Saved hosted-JavaScript replay passed 938 finite checks and reproduced the full 600985-byte return exactly. All 12 runtime and two initializer edits have complete inverses. Eighteen existing source-interface checks cover the executable test and binding entry. Three added source assertions verify the complete Owner comparison, the original four-field Owner dictionary, and the exact one-predicate suite edit. The core 938-check replay is unchanged and was not rerun for this correction.

No CPython/HIA compilation, native Tensor execution or fixed-Torch execution has run for this increment. No branch ref or canonical installed source has been modified.
