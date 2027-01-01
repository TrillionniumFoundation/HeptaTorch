# Empty zero-stride HIA gradient successor

This successor changes one comparison in the complete `te_empty_contiguous` body from `compare.gt(av26,av27)` to `compare.ge(av26,av27)`, where `av26` is a stride and `av27` is zero. It admits zero strides for empty tensors whose descriptors already satisfy the existing geometry and caller checks. The sole direct caller enters this helper only on the zero-element path. Nonempty control flow, descriptor reads, signatures, call edges, geometry capacity and the original 14 compilation limits are unchanged.

The predecessor is the complete CP150 positive-stride runtime (15,674,964 bytes, SHA256 `c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8`). The successor is the same length with SHA256 `ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2`. The original builder has actually applied and rechecked the complete 64-unit tree: 4,483 functions, 44,388 blocks and 210,013 instructions. Exactly 4,482 functions and 63 units remain byte-identical. The changed whole unit and both complete function bodies are included.

## Actual validation

The unchanged original HIA VM ran six complete cases for dtype codes 5 and 6 (Half and BFloat16), at ranks 5, 17 and 64. They include a zero nonsingleton stride, all-zero strides and mixed positive/zero strides. Each predecessor backward returns zero. Each successor backward returns one, creates an empty gradient, and a second backward advances the same gradient from version 1 to version 2. The complete Mac batch passed in 40.970436333 wall seconds and 40.460034 CPU seconds.

The full original 149-case caller population also passed on Mac, in 33.705857042 wall seconds and 33.277379 CPU seconds. All 149 complete output states and first-trap observations agree; 148 complete traces agree. The only changed return is the intended zero-nonsingleton stride edge. All signed-high-bit, malformed-metadata, header-truncation, actual first-trap, nonempty and capacity controls are retained. The controller inverse records every change from CP150, including the two predecessor expectations already repaired by CP150 and the one newly admitted zero edge.

The full64 application report passed in 1.048234292 wall seconds and 0.988896 CPU seconds. It used the unchanged original builder and re-read every generated output. This is source construction, not native compilation.

The Linux six-case rerun also returned functional success. Its original report records 110.019838666 CPU seconds, exceeding the unchanged 90-second CPU budget, despite a `(90,90)` limit readback. It is explicitly classified `FUNCTIONAL_PASS_RESOURCE_ADMISSION_FAIL`. Its wall time was 110.56197262299975 seconds, below 120, and the address-space limit readback was 2 GiB. Independent small probes did kill a 1-second CPU child and reject a 128-MiB allocation under a 64-MiB address-space cap; they do not resolve the complete-run discrepancy. All original Linux reports and streams remain intact.

## Reproduction and evidence

`controls/APPLY_ZERO_CANDIDATE.py` accepts the verified CP150 full64 tree via `--baseline-root`, a fresh `--output`, the unchanged `original/ORIGINAL_BUILDER.py`, and the complete `--before-function` and `--after-function` bodies. It refuses different source pins, changed limits or existing output paths. The VM controls retain their original 90 CPU /120 wall-second limits and 20,000,000-step limit per VM instance.

The core contains all actual reports, complete controller inverses, full changed HIA unit, original VM/builder, Mac terminal responses and Linux resource-failure observations. The complete newly generated compressed owner/trace bodies still await their separate transport ledger; their metadata in the reports is not claimed to be full Git custody. The predecessor CP150 archive is separately complete and is not reused as successor execution evidence.

Mac has no enforced RLIMIT_AS here; the restored Linux executor has no qualifying aggregate cgroup or systemd user bus. Native image/machine/stack checks and full SOURCE/Core admission remain separate. The private helper already admitted unsigned high-bit strides before this successor; the existing public/gradient/momentum signed checks remain in force. `tb221_contiguous` keeps its own stricter stride checks. This increment does not establish unrestricted PyTorch empty-layout parity or full rewrite completion.
