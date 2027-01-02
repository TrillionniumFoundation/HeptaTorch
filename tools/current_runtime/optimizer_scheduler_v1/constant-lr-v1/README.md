# ConstantLR: original HIA arithmetic, complete source and machine evidence

This candidate extends the existing HIA 61131 version-3 numeric route with ConstantLR chain and closed-form modes. Python supplies the compatible scheduler object, validation, scalar transport, and state serialization. The multiply, reciprocal, coefficient evaluation and typed result occur in HIA; epoch/step counters retain the existing HIA route.

Only three existing bodies in f64_normalization_math_r46_v1.hepta change: linearlr_command_v1, linearlr_header_valid_v1, and linearlr_value_v1. There are no new functions or imports. The original mode-0/mode-1 LinearLR calculation blocks are retained exactly. All other 4,665 function bodies, all public signatures, all 64 unit imports/exports, and all 14 original limits are retained. Unit26 remains at its original 256 declarations.

## Actual completed observations

* Source session 58753: complete113 construction and both original64 source gates PASS, 8.106821 child CPU seconds and 8.259212656 wall seconds under 60 CPU / 90 wall / 2 GiB.
* Scalar-component session 46801: 254/254 original-VM components PASS, comprising the unchanged 122 LinearLR components plus 132 ConstantLR components. The scalar oracle is actual CPython arithmetic, not Torch. Full original traces are preserved.
* Native session 67065: all 64 new compilations and one link PASS, 113.710494283 wall seconds with original 600 overall / 120 per process / 4 GiB and all 14 caps. Image: 16,363,520 bytes, SHA256 09b50984c09cd7378b2c0999b3f2aacd4d44378a8191f7bb6fce73abf6f6a61e.
* MACHINE session 13546: all 64 object bodies, 27,457 imported calls and required stack 471,744 bytes PASS. CPU 8.057749 / wall 8.253897365, original 600 wall / 4 GiB.
* The source/client/VM capsule preserves all 698 ZIP members (36,966,061 expanded bytes) in 18 complete Git parts. The native/MACHINE capsule preserves all 241 ZIP members (93,257,965 expanded bytes) in 45 parts. Both independent restorers completed full CRC, SHA256, Git-blob hash and DEFLATE EOF verification. No old physical identity is inherited by a restored copy.

The original failed pure client-generation assertion is retained; it occurred before candidate files were written and did not execute a model/native process. It was repaired by using a whole-expression inverse instead of a non-unique literal replacement.

## Scope

This release is source/VM-component/build/machine evidence. ConstantLR actual Torch reference and public native application are not yet executed at this core checkpoint. These local results do not grant formal cgroup, fullSOURCE, full Owner, unbounded integer, Tensor-LR or whole-PyTorch compatibility. Supported typed scalar transport is the existing binary64 / signed64 integer / Boolean domain, with original explicit refusal outside that domain.

## Complete restoration

From this installed directory P, run:

```sh
python3 P/RESTORE_SOURCE_VM_CLIENT.v1.py --frozen P/source-custody-v1 --output /new/source-readback
python3 P/RESTORE_NATIVE_MACHINE.v1.py --frozen P/native-custody-v1 --output /new/native-readback
```

The first restores the exact complete package under restored/source-recovery-v2/result/package, its original ENTRY, all source relations, client15 and the original 254 VM traces. The second restores all original native/MACHINE inputs, objects, image, reports and protocol files. Each restorer accepts only a new output directory and verifies every body before reporting PASS. The constructor remains separately available with --package, --entry, --patch and --output, bound to the original complete LinearLR113 parent.
