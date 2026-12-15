# Native HIA Tensor.unfold227

This module implements the bounded CPU strided, no-gradient Tensor.unfold view
operation in HIA: geometry calculation, validation, allocation of private
geometry, real root retention and opcode 227 dispatch. No Tensor data is copied
or converted. [PROTOCOL.md](PROTOCOL.md) defines all arguments, ownership,
representation limits and error statuses.

Five authored functions and a retained parent-dispatcher alias add six native
functions. Every inherited non-dispatch function stays byte-identical and the
complete old dispatcher remains available. The composer checks the complete
parent inverse, unique SSA names, native dependencies and unchanged ownership
helpers; it admits no new external runtime dependency.

## Exact parents and native build

| Parent | Complete source SHA256 | Result |
| --- | --- | --- |
| Corrected layout2038 | 35bbfce96fc2472860289fc44b91a77fc07b5161bc7757ff8927c57a3b627927 | 2044 functions |
| Integrated layout2096 | b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54 | 2102 functions |

The 2096 parent includes the existing automatic-backward chain alongside
expand225 and corrected raw-byte repeat226. Earlier runtime acceptance is
not inherited by the new executable. Use new output directories:

    python3 -I -S -B tools/current_runtime/rankn_unfold_v1/build.py \
      --parent /absolute/path/to/layout2096/composed/aggregate.hepta \
      --compiler /absolute/path/to/stack-module-compiler \
      --linker /absolute/path/to/generator-session-linker32 \
      --output /new/unfold227

Both tools are pinned to their complete known binaries. All application
objects are compiled afresh; this command does not claim a new toolchain
bootstrap or runtime qualification.

The observed 2102 build used 38 units:

- Complete HIA source: ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae
- Actual native ELF: 2ecb889eba65eaac72a1bbd371130d692aec9835792e7f29691fd183b12ec060
- Authored kernels: 47b9bc4430c4a5afed4e8f801c1fbff465e2ac532f69f3c485997fdc992f87ed

## Executed finite native gate

The frozen 1800-recipe population has canonical SHA256
7d4a86af32784b87d23adc614f9029a48ae9ba48d57ae88561f473c697e25cf0.
It covers six dtypes and input ranks 0, 1, 2, 3, 4, 5, 8, 32 and 63,
including 918 retained-view inputs, 996 zero-window cases, 192 empty-input cases
and 720 negative-dimension cases. Raw Bool bytes, signed zero and NaN payloads
are included.

    python3 -I -S -B tests/rankn_unfold_v1/native.py \
      --runtime /new/unfold227/native/heptatorch \
      --build-report /new/unfold227/native/build.json \
      --output /new/unfold-native

The complete observed run passed 1242 successful views and 558 argument-error
cases. Additional controls passed 13 header/handle refusals, 20 explicit
gradient refusals, two failed transactions with successful prefixes, five
native representation refusals and the maximum newly-created empty dimension.

That run executed 12357 frames, 11035 whole-Owner observations and 1840
byte-identical rollbacks. All 58 native sessions exited successfully with
complete stdout/stderr EOF. Every successful recipe checks all result
metadata and logical bytes, actual Storage/Version identity, private geometry,
survival after public source/root release, stale-root rejection, the exact
full-storage effect of native alias mutation, one shared Version increment
and final reclamation.

**Actual Torch was not executed in this run.** Expectations came from the
separately labelled analytic rule model. The result is
PASS_NATIVE_UNFOLD_ANALYTIC_CASES, not an actual Torch differential receipt.

There are zero representation-refusal cases in the frozen population itself.
Five separate controls cover rank 65, output dimension overflow, signed stride
overflow, logical work overflow and unsigned shape-prefix overflow. They are
not counted as matching Torch exceptions; Torch may accept operations outside
this native representation.

This finite corpus mainly selects first/last axes. It is not an exhaustive
enumeration of intermediate axes, all supported metadata or the full Torch
contract.

## Independent actual Torch collection

The collector imports the locked CPU Torch package and calls its Tensor.unfold.
It never imports the analytic model or HIA implementation. It verifies the
exact original wheel, every immutable installed member, actual CPU library
mappings and complete producer sources before and after execution.

    /path/to/pinned-python -I -B tests/rankn_unfold_v1/reference.py \
      --wheel /path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
      --output /new/unfold-torch-reference
    python3 -I -S -B tests/rankn_unfold_v1/native.py \
      --runtime /new/unfold227/native/heptatorch \
      --build-report /new/unfold227/native/build.json \
      --reference /new/unfold-torch-reference \
      --output /new/unfold-actual-differential

Optional --lock names an existing cooperative lock file. The collector observes
actual geometry, complete raw storage, alias mutation and the root TensorImpl
after input release. Python weak-reference facts are recorded separately from
C++ ownership. To emit only the frozen inputs without executing Torch:

    python3 -I -S -B tests/rankn_unfold_v1/reference.py \
      --emit-cases /new/unfold-inputs.jsonl

An actual successful Torch output outside the native representation stays a
Torch success in the reference. The reader records its native refusal in a
separate category, avoids a large logical-value traversal and excludes it from
accepted-domain differential counts. Native profile controls and actual
upstream argument errors are never merged into a parity claim.

## Provenance and remaining gates

The complete official [TensorShape.cpp](upstream/TensorShape.cpp), at Torch
commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, and its [LICENSE](upstream/LICENSE)
are tracked. [verification.json](verification.json) records the observed
bounded result, producer identities and complete local evidence-inventory
digest. Full raw transport and Owner snapshots remain in the recorded build
directory for replay and inspection.

This entry adds no unfold backward formula, accelerator kernel or Python API
binding. Full original runtime regression on the new image, real allocation
exhaustion for this view, actual Torch differential and complete fixed PyTorch
compatibility are independent gates. Reports retain runtime_qualified=false
and full_pytorch_rewrite_complete=false.

Interrupted attempts have no complete receipt and are excluded. The completed
run binds the final persistent source and executable; pre-reset source hashes
or runtime results are not transferred to it.
