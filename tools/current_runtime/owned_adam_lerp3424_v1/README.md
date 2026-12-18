# Owned Adam scalar/tail lerp refinement

This HIA implementation fixes two actual signed-zero mismatches in the original fixed Torch AMSGrad matrix, and the same shared computation in ordinary Adam/AdamW. The original failed 3424 comparison remains available in tests/owned_amsgrad3410_v1/fixed_evidence. Its cases and thresholds were not changed.

## Actual result

| Check | Observed result |
| --- | --- |
| Full source structure and parent inverse | PASS; 3427 functions, only 2 original call sites changed |
| Two independent native builds | PASS; 30 units, 97 complete products per build, all bytes and modes identical |
| Original fixed 16-case matrix | 16/16; 187 snapshots, 1962 frames, zero mismatches |
| Separately preregistered extended matrix | 68/68; 408 snapshots, 3994 frames, zero mismatches |
| Same extended matrix on unrefined 3424 | 20/68; all 408 snapshots executed; 920 retained signed-zero mismatches |
| Unchanged original lifecycle controls on refined image | 5/5; 229 frames and 60 exact F32 values |

The original matrix includes nonbinary beta1/beta2 and epsilon, continuous multi-step Adam and AdamW in both standard-Python-scalar and wire-F32 modes, ordinary finite controls, empty tensors, None versus zero gradients, and NaN behavior. The fixed numerical policy is absolute 1e-6 plus relative 1e-5, NaN-category equality and exact signed zero. It remains unchanged. Of 4236 original-matrix values, 3091 are bit-exact and 1145 finite values pass that combined tolerance; maximum absolute error is 0.00000286102294921875. The 29866 extended-matrix values are all bit-exact. Metadata fields compared exactly are shape, strides, requires_grad, version, storage_offset and storage_bytes; is_leaf is not exposed or claimed here.

The extended matrix separately covers ordinary/AMSGrad Adam/AdamW, empty/scalar/contiguous/transposed layouts, sizes around the AVX2 16-element boundary, zero and standard nonbinary betas, and repeated None/negative-zero/positive-zero gradients. Its leaf gradients are seeded with autograd.backward to match the native leaf-seed operation. The baseline failures independently establish the ordinary-path defect.

Both actual reference runs retain the original fixed private Python, normal site initialization, all eleven unchanged original predicates, the original exclusive lock and complete private custody equality. The observed runtime is Torch 2.15.0+cpu, AVX2 and one thread. The lock is released before native comparison. All comparison and lifecycle jobs above have authoritative terminal exit status and complete stdout/stderr evidence.

## Implementation and fixed identities

Parent HIA: 11182522 bytes, SHA256 2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2.
Refined HIA: 11188689 bytes, SHA256 e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf.
Paired native image: 12603392 bytes, SHA256 358069a990c2dc8a1179e74198c67a582568b18315c077d71acd7c7ed903b527.

Three added HIA functions determine the common coalesced inner span from actual exp_avg and gradient descriptors and select the actual CPU scalar/tail lerp expression. Only owned_adam_element and owned_amsgrad_element4 call sites change. The generic lerpf and all other 3422 original functions remain byte-identical, with a full source inverse. At unit weight, scalar/tail lanes use the negative of (1 - weight), preserving the CPU negative-zero coefficient. AVX2 full 16-element prefixes retain the original vector coefficient (weight - 1). All non-unit weights retain the original result unchanged.

The actual existing owned optimizer admission chain is owned_adam_fill_group -> public_f32 -> public_node. public_node rejects rank greater than 4 with error 7 before the parameter is admitted. Moment allocation independently retains the rank <= 4 descriptor boundary. None of these guards is changed. Therefore inline descriptor shape/stride reads at +96/+128 match this existing optimizer domain; this change does not add rank-n optimizer support. Complete parent-source extracts and a precise boundary proof are retained under evidence.

## Rebuild and compare

Run compose.py with --parent pointing to the exact admitted 3424 aggregate.hepta and --output naming a fresh directory. Run build.py with that --source-work, the same --parent, the original eight pinned --builder files, compiler, linker and supervisor, and a fresh --output. The builder refuses differing sources, limits or tools, cold-builds twice and rereads complete inputs and products. The fixed builder snapshot already shipped under owned_amsgrad3410_v1/builder is compatible with builder-lock.json.

The two comparison drivers live in tests/owned_adam_lerp3424_v1. compare_original16.py is the complete original driver with only its admitted native/source SHA bindings changed. compare_extended68.py binds the two known baseline/refined image-source pairs to the preregistered extended reference. The original test_native.py lifecycle suite is reused unchanged. Retained execution receipts give exact executed arguments.

## Evidence and limits

All twelve full native/reference reports, inventories and traces were losslessly transferred, independently decompressed locally and checked against complete original byte counts and SHA256 values. The full original JSON bytes are committed under tests/owned_adam_lerp3424_v1/evidence, including both failing baseline and passing refined trajectories. The transport manifest records the compressed transfer; no reconstructed numerical data substitutes for an observation.

The first optional lifecycle launch 4e12 was launch_unknown. After its private job directory was actually observed absent, an exact-digest future fence was confirmed. Its historical execution remains UNKNOWN. The independent fresh-output 4e44 run supplies the lifecycle PASS above; it does not rewrite 4e12.

The maximum/NaN/signed-zero probes are actual CPU reference observations; they do not qualify a separate native maximum API. This qualification is scoped to owned CPU F32 Adam/AdamW and the explicit matrices above, with existing admission/refusal rules. It does not transfer to another runtime image, device backend, dtype, arbitrary high rank, or global PyTorch coverage.
