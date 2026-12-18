# Owned CPU F32 Adam / AdamW rankn extension

This candidate extends the qualified 3427 HIA source to 3449 functions. It is an independently derived implementation candidate. The HIA source and both cold native builds have completed successfully; numerical and lifecycle qualification of this candidate is pending.

## Actual implementation domain

CPU F32 trainable rank 5 through 64 leaves with the existing rankn descriptor validation, non-overlapping separable layouts, and the existing 16777216 element descriptor bound. Dense permutations preserve moment strides; layouts with holes allocate contiguous independent moment storage. High-rank nonleaf parameters and other dtypes retain refusal. Existing rank 0 through 4 paths use their original implementations.

The optimizer retains the existing 96-byte state entry, three/four state masks 14/30, and scalar step Tensor. New moment Tensors use the existing rankn geometry-hold allocator, storage owner, and real private Tensor references. Parameter, moment and gradient addressing uses actual external shape/stride holds. The signed-zero scalar/tail lerp refinement retains its arithmetic and gains rank-aware geometry access.

High-rank leaf checks now account for optimizer private references as well as graph and gradient references. The new counts must satisfy total = graph + private + gradient, and the unchanged optimizer census still proves each private reference against actual group/state slots. Existing geometry, incarnation, storage, version, dtype, public-count and descriptor checks remain. No descriptor fields are temporarily hidden from validation.

The changed integration points include owned_adam_fill_group/new_moment/element/command/zero, owned_amsgrad_element4/audit_state3/audit_state4, owned_adam_lerp_coordinate/vector_lane, and narrow rankn leaf/descriptor/private-reference adapters. Generic public_node, valid, taddr, typed_descriptor, ordinary arithmetic and all other 3413 original functions are byte-preserved. The whole 3427 parent is recovered exactly by the recorded inverse.

## Reproduction and evidence

Use the exact complete parent aggregate (11188689 bytes, SHA256 e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf):
`python3 -I -S -B compose.py --parent PARENT --output FRESH_SOURCE_DIRECTORY`.

Candidate aggregate: 11246732 bytes, SHA256 c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb.
The original frozen HIA checker validates typed CFG/SSA/call arity for all new/changed functions.
The H source job 1a288a8c8b4-774e-4f3b completed exit 0 with full streams.

Paired native job 1a288a938fe-774e-4f3e completed exit 0 with 1183 stdout bytes, zero stderr and full EOF. Both independent 30-unit builds produced the same 12660736-byte image, SHA256 3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944, and all 97 products per build have identical bytes/modes. The unchanged compiler, linker, eight builder inputs, process supervisor, original Image16 limits and complete input/output rereads are enforced by build_native.py.

The 48 preregistered rankn reference cases contain 384 snapshots: Adam/AdamW, ordinary/AMSGrad, rank 5/rank 64, standard nonbinary betas and eps, dense permutations, holes/offsets, empty tensors, signed zero, defined zero gradients and None. These are declared test inputs, not reported passes. Actual fixed-Torch custody, comparison, original 84 numerical cases and original five lifecycle controls on this candidate are still pending.

This package does not claim a complete PyTorch rewrite or transfer the parent image's runtime qualification to the new image.
