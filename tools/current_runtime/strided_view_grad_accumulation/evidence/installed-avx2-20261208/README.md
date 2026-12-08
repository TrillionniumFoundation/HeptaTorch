# Installed AVX2 sum instruction evidence

These files record the actual float sum instructions from the installed pinned
Torch CPU library. The 440,280,512-byte libtorch_cpu.so has SHA-256
afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170.

compiled-sum-phases.json maps the selected instruction addresses, ILP slots,
cascade fold levels and horizontal merges to the three saved disassemblies.
The symbol scan preserves the actual symbol lookup. The outer disassembly
contains additional instructions beyond its selected function; every instruction
used in the phase report is inside vectorized_outer_sum<float>.

This is disassembly evidence only. It performs no Torch tensor or HIA tensor
execution and grants no numerical qualification. Uniform NaN payload probes can
hide differences between independent accumulation slots; the separately executed
582-case generic-gradient matrix retains all 96 isolated slot and fold-level
cases.

The report names a PyTorch documentation source commit to explain the templates.
That documentation commit is explicitly not asserted to equal the git version
embedded in the installed wheel. The saved instruction bytes and library digest
identify the implementation actually inspected.
