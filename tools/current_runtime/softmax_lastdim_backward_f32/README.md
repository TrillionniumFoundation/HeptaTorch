# F32 last-axis Softmax / LogSoftmax backward

Frozen parent: da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9.
Frozen candidate: cb8d2a9d786ef6bd3a248565c58f79da144d6b90ddabc426ce86a1648970ba8e.

The candidate changes only back_softmax_group and adds five HIA helpers. The other 1232 parent functions remain byte-identical. project.recover_parent reconstructs every byte of the complete parent; source-contract.json pins the helper and original-body files.

A dtype/last-axis/operator guard selects the fixed AVX2 reduction tree. Softmax retains separately rounded grad*y products and additions. LogSoftmax uses the existing integer HIA fmaf for the final grad-exp(y)*sum single rounding. Public arithmetic and forward functions are unchanged. The fixed machine code has accumulator-first half reduction, then permuted-first quarter/pair reductions; the partial tail also reverses addition operands.

Actual native results on 84 official backward cases: Softmax 27/42 -> 42/42; LogSoftmax 25/42 -> 42/42. This repairs 32 complete-state failures. Four additional non-last-axis cases have identical complete native parent/candidate states. Each image consumes 88 frames. All six compile/link/execute subprocesses exit 0 with empty stderr, both EOFs and no timeout.

The reference uses actual torch.softmax(...).backward and torch.log_softmax(...).backward, fixed PyTorch 2.15.0+cpu / git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e / AVX2, with 12567 installation members identical before/after. Saved official y isolates backward from HIA forward. Seven predeclared families cover varied logits, cancellation, signed zeros, subnormals, wide logits and 64/65/128/129 boundaries.

See ../softmax_lastdim_backward_f32_native_qualification for raw states, full reference/native streams and receipts. Rebuild source with python3 project.py --parent PARENT --output NEW_DIRECTORY.

This component does not claim NaN-domain, scalar-special-path, complete autograd, complete runtime, source800 ancestry or final cold-pair qualification. Those remain separate final admission gates.

Primary sources: https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/SoftMaxKernel.cpp and aten/src/ATen/cpu/vec/functional_base.h at the same commit.
