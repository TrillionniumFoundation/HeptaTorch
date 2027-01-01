# Version-4 SGD internal-overlap mutation order

This component repairs the point at which definite internal overlap is rejected. For a nonempty destination with size greater than one and stride zero on an axis, metadata validation succeeds and the actual write raises semantic code **611304**. Parameter writes therefore retain existing momentum updates performed earlier in the same step. A self-overlapping momentum buffer is rejected before its first write. Other invalid layouts keep their existing argument-error behavior.

The HIA change modifies four original functions and adds `r67_sgd_zero_stride_overlap_v4`. All 4,525 original function ABIs and headers remain identical, and the other 4,521 bodies are byte-identical. The write paths for command versions 1–3 remain intact. The current Python client's optimizer recognizes 611304 and raises the corresponding RuntimeError; the other 13 client files and its complete Adam implementation remain unchanged. No generic status 7 is relabeled.

## Actual validation

The complete 113-file /64-unit source package passes in 8.2755 total child CPU seconds under the original 10 CPU seconds /15 wall seconds /256 MiB. A distinct native build compiles all 64 objects and links a fresh image under all 14 unchanged limits. The image is **16,773,120 bytes**, SHA-256 **5740d04417a92693426e1010660ebf3d6eac881c0be4c16309711a56f191369d**, leaving 4,096 bytes below the image cap.

All 12 real-native mixed-group and overlap scenarios match the fixed Torch reference, including parameter and gradient bytes, momentum bytes, tensor versions, state dictionaries, exception type/text and subsequent steps. They include all eight original failing/control inputs and four added self-overlapping momentum cases. Total waited child CPU is 37.498824 seconds under the original 90 /120 /2 GiB bounds.

The separate normal-path run passes all 48 cases, all 5,464 request/reply frames and 88 version-4 updates. Its 288 complete parameter/gradient/momentum fields also match the previously executed fixed Torch reference. All 17 native-run input bodies remain unchanged. That comparison does not rerun Torch.

## Restore the complete source and image

Run from this directory:

```bash
python3 -I -B RESTORE_COMPLETE_REPAIR.py \
  --capsule-dir complete-delivery-v1 \
  --output-zip restored/HeptaTorch_SGD_Overlap_Order_Complete.zip \
  --source-package restored/package \
  --native-image restored/heptatorch
```

The restorer verifies every original file and restores the original executable mode on the image. The exact complete source profile is `restored/package/PROFILE.json`, and the complete runtime is `restored/package/source82/tools/current_runtime/source/runtime.hepta`. Use the current `client/heptatorch` package with this image. The earlier repository `bindings/python` folder belongs to a separate ABI baseline.

The capsule preserves all **982 original files /199,173,233 decoded bytes**, including complete successful and failed source constructions, all 65 native-tool products, both API cohorts, controls, before/after source relations and original traces. Its ZIP SHA-256 is **17ab13661f2d67a37a99279192276834b2f50f97ca959f181ead995c00abf313**. Actual complete restoration, including all 113 source files and the image, passes in 3.592883 CPU seconds under the original 10 /15 /256 MiB gate.

The original export-regex refusal, final-inventory MemoryError and stale exact-image-extent refusal remain preserved. Their fixes change the control implementation or exact input binding, while retaining every verification and resource cap. Original source job 11116 remains UNKNOWN. This component does not claim whole-machine, aggregate-cgroup, full-PyTorch or universal overlap-layout qualification.
