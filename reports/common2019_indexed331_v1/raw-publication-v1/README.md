# Complete raw evidence publication in progress

The original indexed331 native gate and separate Tensor/Saved offset scan passed. The complete raw archive was decompressed and every member was checked for bytes, SHA-256, mode and unique census, followed by unchanged source/build/physical checks. Exact counts and identities are in `archive-report.json`.

Publication uses four independent Git branches, private indexes and a private object store. The fixed shared checkout and index stay unchanged. Each phase retains every Git stdout/stderr and verifies the exact remote commit. `coordinator.py` and the original bounded publisher preserve the per-file and 80 MB phase limits. The transport supervisor differs from the pinned original only by preserving the existing Git authentication environment. Original native and reference supervisors and budgets are unchanged.

This checkpoint records the actual durable start. Complete remote blob readback, branch union and main integration are pending. It adds zero to the original 35 regression groups, declaration contracts, derivative contracts or subsystem closure totals. Full PyTorch parity remains open.
