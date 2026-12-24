# Native Module state assignment

This package implements Module.load_state_dict(assign=True) for the qualified ordinary CPU F32/F64 parameter and buffer scenarios. It changes exactly Module.load_state_dict and Module._load_from_state_dict in nn.py. The other thirteen client files, the complete Parameter implementation and the native source6 image remain unchanged.

The fixed reference is Python 3.12.16 / Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX512, one thread, with the default swap-module-parameters future flag disabled. The original source6 baseline matches 0/80 assignment scenarios and 4/4 existing-ownership probes. The candidate matches all 80 assignment scenarios and all four ownership probes exactly. Some scenarios intentionally expect errors; the error strings and effects of earlier successful keys are compared without weakening them.

## Resulting behavior

An ordinary checkpoint Tensor becomes a detached native Parameter wrapper that shares Storage and Version with that Tensor. Its requires_grad comes from the parameter already registered in the target module. A checkpoint Parameter is reused as the same object and receives that requires_grad setting. Buffers follow ordinary module registration and retain the checkpoint object. Shared checkpoint objects, storage aliases, tied targets, non-contiguous inputs, scalar compatibility, cross-F32/F64 replacement and cross-session assignment are exercised.

The fixed matrix also covers existing gradients, missing/unexpected keys, shape and non-Tensor errors, strict=False, None and non-persistent registrations, nested modules, metadata, pre/post hooks, extra state and state_dict aliases. Full tensor bytes, shape/stride/offset, versions, gradient state, object identity relationships, registration order and mutation effects are compared to the actual Torch observations. Complete native Owner snapshots and fresh request/response replays are required, including final release of all non-descriptor-page objects.

Existing explicit Tensor.release and TensorSession.close semantics apply. Held old module objects remain valid until released. This patch does not introduce automatic garbage-collection ownership. Lazy/meta state, device conversion, Tensor subclass dispatch, future swap mode and unqualified native dtype/layout/capacity domains remain outside this qualification.

## Rebuild the complete client14

    /usr/bin/python3 -I -B -S tools/current_runtime/module_state_assign_r46_v1/materialize.py --output /absolute/fresh/assign-client

The entry restores complete original inputs and evidence, applies the two complete method transformations to the embedded source6 client14, verifies the expected output for all fourteen files and proves the complete byte/mode inverse.

## Execute the fixed checks through the public entry

    /usr/bin/python3 -I -B -S tools/current_runtime/module_state_assign_r46_v1/qualify.py --image /absolute/path/to/source6/heptatorch --output /absolute/fresh/assign-qualification

The required unchanged native image is 16,007,168 bytes, SHA256 0a6a923c3694b8473f34eb47973e4e3a91c62098f8ec42f1f375b068931486b3. The entry verifies the complete image and fixed native Python binary, rebuilds client14, then executes the original 80+4 observations and exact comparator. The sole control relocation changes PLAN.owner_path to the complete bundled, byte-identical Owner helper; a full inverse is recorded. The original worker, cases, input bytes, comparison policy and timeouts remain unchanged. The native worker runs with -I -B -S and forbids Torch/NumPy imports.

The public run uses the frozen actual Torch reference and does not rerun Torch or recompile unchanged HIA. This client-only capsule contains the complete client source and all qualification evidence; the parent native executable and full parent HIA source are external pinned dependencies. Parent source/cold reports and authority are retained. See PUBLIC_EXECUTION.json and PUBLIC_AUTHORITIES.json for the actual public run after sealing.

The original 0/80 assignment failure, every original private observation, full Owner capture, raw transport, byte inverse and process authority are retained in the UTF-8 transport archives. No broader full-contract registry qualification is claimed.

## Additional post-assignment backward checks

Eight separately frozen ordinary scenarios exercise a real native backward after assignment, including pre-existing gradients on checkpoint Tensors and Parameters, F32/F64, and vector/scalar compatibility. Private and public comparisons both pass 8/8. The original 80+4 matrix, both changed methods and native image remain unchanged. These are additional assignment-specific checks, not the earlier unrelated training8 gate.

    /usr/bin/python3 -I -B -S tools/current_runtime/module_state_assign_r46_v1/qualify_training8.py --image /absolute/path/to/source6/heptatorch --output /absolute/fresh/assign-training8

See TRAINING8_EXECUTION.json and TRAINING8_AUTHORITIES.json. The parent source6 package was reported fully published by the root coordinator at commit 08d24386004824ef82ee2fc575f6206f11f26cce in tools/current_runtime/f64_normalization_saved_messages_r46_v1; its v5 parent is bca4211407ef83c0ceef49d98fc62af2045da17b. The exact source/native pins remain the execution binding.
