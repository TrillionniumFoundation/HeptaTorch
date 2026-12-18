# CPU F32 class-index CE/NLL source, dense-envelope repair v2

This successor removes exactly 17 top-level separator bytes from the first CE candidate. Every generated and replaced HIA function body is byte-identical to v1. The original frozen dense builder is executed unchanged on the entire parent and entire candidate; the source gate retains all eight old corruption controls and adds a ninth actual parser rejection for the extra separator.

The actual first paired-build attempt `1a288937653-774e-4e57` exited 1 during partitioning, before any CE compiler or native image execution. Its original authoritative terminal, complete stdout/stderr and complete outer and inner failure reports are retained here. No failure is relabeled as success. The earlier unknown request was separately future-fenced; its historical outcome remains unknown in the original v1 evidence.

The new local source gate passed with 3,427 functions, 37,299 blocks and 158,230 instructions. Candidate: 11,218,121 bytes, SHA256 db0637b1c4e8611beb73dc95db65d9a15b706f2981307508b170ed97d1c13b5e. The new H request is frozen but has not yet executed at publication time. Native compilation, fixed-Torch reference, numerical qualification and complete PyTorch coverage remain pending. All original source, call, SSA, Owner, process and resource requirements remain required.
