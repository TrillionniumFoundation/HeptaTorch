# Fixed19 F64 MSE none/sum observations

This is a separate executable observation and saved-byte comparison layer. It preserves the exact 33,291-byte nineteen-case plan and does not replace fixed21, public135, cumsum126, or the original mean shared-Parameter case.

## Source preparation

Run this bounded SOURCE entry from a checkout containing the listed files:

```sh
python3 tests/public_tensor_training_f64_mse_reductions_v1/entry.py \
  --repository "$PWD" \
  --contract tools/public_tensor_training_f64_mse_reductions_v1/observers-contract.json \
  --contract-sha256 4ac420d7f23a67b5059dbb3f5f1389a9480cc363d5e902c49d98123e21d2ff6e \
  --report "$RUNNER_TEMP/reductions19-source-preparation.json"
```

The output path must be fresh. Preparation reads and hashes every declared complete source, compiles all declared Python, loads the helper definitions and validates the unchanged full population. The CLI also runs the small declared NON_NATIVE tests of actual scenario control flow: exact population refusal, primary/cleanup preservation and complete first-step retention across a second-step failure. These tests do not execute Tensor arithmetic, the Owner, Torch, native code or an HIA model.

Author-side CPython execution has **not** occurred. The seven new Python files, their finite controls and integration must pass actual CI before any execution qualification.

## Actual parent integration

Load the exact entry source and retain the object returned by:

```python
prepared = entry.prepare(repository, contract_path, contract_sha256)
```

Preparation itself performs no actual observation. Root's existing parent workflow remains responsible for image installation/admission, all prior population gates, complete fixed-wheel custody, process supervision, original resource limits and full process/stream artifacts.

The explicit actual image binding is a three-key mapping:

```python
binding = {
    "source": runtime._proof["source"],
    "native": runtime._proof["native"],
    "runtime_profile": runtime._spec["f64_mse_reductions"],
}
```

It must describe the newly admitted image containing the exact f60c8d component and the public Runtime/nn successor. A null or old mean-only profile is rejected. No executable image or installation receipt is provided or manufactured by this source package.

Use three separately supervised processes. Each cold-native process constructs the original admitted Runtime/Owner and calls exactly once:

```python
retained = {}
result = prepared.collect_native(api, runtime, provenance, binding, retained)
```

The fixed private Torch process first performs the existing original custody and eleven provenance checks, then calls:

```python
retained = {}
result = prepared.collect_reference(torch, provenance, retained)
```

Persist the complete returned object and caller-owned `retained` on success or failure. The complete original result is stored in retention before the final source recheck. Primary exceptions are re-raised; independent cleanup/profile-restoration failures stay separately visible. No failed case, phase or cleanup is retried. No automatic resume is implemented.

The profile still requires fixed Torch d0f2af8, exact original `ATEN_CPU_CAPABILITY=avx2`, matching public/private AVX2 capability, one thread and independent F32 scalar defaults for AdamW step. Both defaults are restored with the original finally ordering and all restoration failures retained.

Each case owns and closes its Tensor and optimizer wrappers. The parent closes the Runtime only after saving the complete observation, and saves the original Owner EOF/exit/event/transport files. The collector does not claim rollback from its Python cleanup.

## Saved-byte readback and comparison

After the native Owner is closed, call separately for cold a and b:

```python
bound = prepared.read_native(
    common, inputs, original_journal, original_wire,
    owner_root, complete_observation, binding)
```

This invokes the unchanged original `read_owner`, `bind_full_snapshot` through the old wire walker, and exact original Saved-error binder. It verifies complete raw frames, EOF, exit zero and every public snapshot. It additionally binds all eight words of every new60121, every57 loss/seed/retain flag and all three60200 mutations.

The complete expected counts per cold image are 19 cases, 21 MSE calls, 20 backward calls, three Saved status6 refusals and four shared training steps. Both inputs of each MSE have full pre/post byte and metadata snapshots; only their frame positions may differ. Empty mutation must demonstrably increment Version, otherwise its case fails.

Finally call:

```python
comparison_retained = {}
comparison = prepared.compare(
    complete_profiled_reference, cold_a_bound, cold_b_bound,
    binding, comparison_retained)
```

All 38 finite comparisons require exact full logical bytes, words, shapes, strides, offsets, Versions, gradient flags and complete optimizer states. No numeric tolerance is introduced. Native-specific frame locators and metadata are omitted from the cross-runtime value projection only after the strict original frame binding. Only the three declared Saved errors map native status6/opcode57 to the actual fixed Torch Saved RuntimeError; their full original errors remain in the inputs and wire proofs.

A passing finite comparison does not install or qualify an image. The parent must still require original270 public comparisons, cumsum252, old mean30 and shared-mean2, plus all native build/ELF/stack/Owner/source/process gates.

## Exact case scope

The 19 original specifications are unchanged. Even ordinals use Runtime.mse_loss; odd ordinals use nn.MSELoss, and both execute the same declared reduction. The two shared-Parameter cases each use two functional Linear branches with the same weight/bias objects and two complete AdamW steps. They do not claim Module registration coverage.

Ranks0..4, equal-shape contiguous F64 inputs, explicit same-shape none seeds, scalar sum seeds, numel-one implicit seeds, empty tensors, signed zeros, nonfinite words, retained none->scan->sum and three Saved mutations are included. Broadcast, arbitrary noncontiguous layouts, rank5, extra dtypes and unspecified graph families are not admitted.

The HIA component's five replacements/eight literal edits and six added functions were reviewed within the requested finite scope. Mean mode0 delegates original mean arithmetic; both directional none/sum VJPs use independent subtraction and the exact multiplication order. Whole-graph, SSA and actual numerical qualification remain owned by the separate image pipeline.
