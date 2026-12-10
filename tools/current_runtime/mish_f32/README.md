# Native Mish F32

The current candidate passed its complete bounded qualification: 2,632 main matrix cases, 1,320 first backwards, 26 lifecycle and dtype controls, actual allocation failure and recovery, and complete pure replay of every recorded predicate. It adds command 3 / selector 65553 and graph operation 74 to the exact 1,027-function parent, producing 1,034 functions.

Forward and first-order backward execute entirely in HIA. The kernel uses native scalar/vector exp and log1p, a native small-argument tanh helper, and explicit F32 fused operations matching the pinned CPU reference. Mish saves the actual input, creates one owned gradient contribution, permits output mutation, and rejects changed saved-input Versions. No Python or Torch numerical callback executes inside the native runtime.

The source audit found existing parameterized Hardshrink and Softshrink implementations. This directory implements the genuinely missing Mish operation and retains the census and upstream source identities.

## Verified version

- Parent source: `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4`.
- Candidate source: `d20cd6c982eb3baefe7987592c51a31e9df51b4812cee0e6894313e407fcee4b`.
- Native ELF: `a21256840e47d5dd93ab9ea85edaeab90a9df1f80fd40b9d6a902fc88096f3a8`.
- Source contract: `8b9c218d9742bf5cda90c901d5f2aa80518a300c4c18956a905c06e551313b1b`.

The pure reader consumed 167 native processes, 44,853 frames and 15,252 physical Owner files representing 10,662,387,888 uncompressed bytes. It reexecuted all numeric, metadata, lifecycle, saved-input, release and rollback predicates without importing Torch or executing the native program. It reuses the frozen predicate code and does not claim an independently reimplemented mathematical oracle.

The finite comparison remains `abs(actual-reference) <= 2e-7 + 2e-6 * abs(reference)`. Metadata, NaN classification, infinity sign, zero classification in both directions and zero sign are exact. These requirements were frozen before native measurement and were not relaxed after failure.

## Retained failure and repair

The first candidate passed the complete main matrix but failed recovery on the same mutated view: generic record refreshed the parent history after the new output had been allocated, giving the parent a later order than its child. Version 2 refreshes the actual view before reading input metadata or allocating the Mish output. The strengthened gate verifies that the old target still rejects with its original SavedTensor version error after the new forward, that the refusal preserves the complete Owner, and that the new target then backpropagates through the same view. The complete first failed source and its evidence remain under `evidence/native-v1-failure`.

See [RESULTS.md](RESULTS.md) and `evidence/verified-v2` for the complete identities and report records. The report bundle is distinct from the complete raw execution archive. The latter retains every producer request, response and physical Owner file and is transported separately.

This is a bounded out-of-place CPU F32 and first-order-autograd implementation. F64, Half, BF16, in-place, higher-order and full PyTorch API completion remain separate work. The Softsign, Tanhshrink and LogSigmoid candidates are not implicitly included; no qualification transfers to a later combined source.
