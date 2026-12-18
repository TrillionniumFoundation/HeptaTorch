# Public F32 L1 forward/backward matrix

The frozen matrix contains 192 cases, 288 backward calls, 1,680 public Tensor snapshots, 6,624 expected frames, and 20,160 compared Tensor fields. Cases cover scalar through rank 4, broadcasts, empty tensors, signed zero, subnormal values, NaN payloads, infinities, and no/input/target/both gradient roles, for all three L1 reductions.

The entire comparison policy is declared in `source/native/cases.json`: finite absolute tolerance 1e-6 and relative tolerance 1e-5; exact metadata, zero, infinity and NaN bits. The pure comparer reconstructs every complete saved request/response and native row before comparing all declared reference snapshots. It does not launch either runtime.

## Actual status

The complete 13-file native observer source gate passed on Primary, including all three original source inverses and unchanged resource/terminal predicates. The comparer passed syntax checking and five malformed/truncated-frame rejection controls. Numerical replay is pending.

Fixed reference job `1a28a685dd4-774e-6136` completed with authoritative exit 0, 426 stdout bytes and zero stderr bytes. The coordinator retains the original eleven fixed-environment predicates, actual Python identity, complete private before/after custody, original oracle lock and 1,200-second worker limit. Complete result archive readback is pending.

Native request `1a28a6c6a1c-774e-614b` remains historically unknown, with its future-fence management result unconfirmed at this publication. Its original request is not replayed. Exact source, request, launch and reconciliation history are retained. No native numerical qualification is granted.

The image is pinned to the paired L1 build in `tools/current_runtime/l1_loss3599_v1/`. This new matrix does not inherit the parent's optimizer qualification, replace the original fourteen-field Owner checks, or close full PyTorch compatibility gates.
