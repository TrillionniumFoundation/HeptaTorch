# Tensor.softmax and Tensor.log_softmax

This package adds the two Tensor methods to the pinned source6 client. They call the existing HIA normalization entries; numerical work and automatic differentiation remain native. The source change adds two complete methods and preserves the other client AST and all 13 other files.

The original fixed 200 scenarios passed against an actually executed Torch reference at commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. All 1,536 numerical fields were identical, and every case passed Owner cleanup and a new-process complete-wire replay. The unchanged baseline fails all 200 because the methods were absent. BASELINE.json, the original controls, and complete source inverse are retained.

## Reproduce

First reconstruct and build the source6 dependency at tools/current_runtime/f64_normalization_saved_messages_r46_v1, published in commit 08d24386004824ef82ee2fc575f6206f11f26cce. Supply its generated client14, the native image with SHA256 0a6a923c3694b8473f34eb47973e4e3a91c62098f8ec42f1f375b068931486b3, and the pinned Torch Python installation.

Run python3 with -I -B -S and this package's run.py, supplying --client14 /absolute/source6/generated/client14, --native /absolute/source6/native/heptatorch, --torch-python /absolute/pinned-torch/bin/python, --source-inputs-sha256 with the SOURCE_INPUTS.json digest from the publication handoff, and --output /absolute/fresh-output.

The entry reconstructs the modified client, verifies the full file inverse, executes actual Torch and native processes, compares the same 200 scenarios, and retains every result, Owner record, and fresh wire replay. Only the relocated Owner helper path changes in the fixed plan. QUALIFICATION.json records the actual public execution when the package is sealed.

## Scope

The fixed population covers contiguous CPU float32/float64, rank zero through four, explicit positive and negative integer axes, omitted or same-dtype output selection, plain and differentiable inputs, no_grad, empty dimensions, and two invalid dimensions per operation and dtype. Cross-dtype conversion, other layouts/devices/dtypes, named dimensions, all argument-overload messages, and higher derivatives require their own qualification. This package does not promote a default runtime or declare full PyTorch parity.
