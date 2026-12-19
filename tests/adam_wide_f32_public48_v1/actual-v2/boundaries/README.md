# HTOPT066 F32 and mixed parameter boundary observations

The complete 88-case public native matrix and independent pure replay both passed. These observations preserve the declared HIA protocol and transaction behavior; they do not claim fixed-Torch numerical parity for the deliberately invalid or extreme state values.

The frozen plan covers:

- 48 cases with a fractional step counter in the later parameter: Adam/AdamW × AMSGrad off/on × minimize/maximize × F32/F64 step dtype × parameter dtype pairs F32/F32, F32/F64 and F64/F32. A rejected step preserves every observed parameter, gradient, state field and version, and repairing the counter permits the next step.
- 16 large-counter cases with F32 parameters and both state counter dtypes, checking the observable counter after the increment.
- 8 negative-counter cases that additionally reject versions 0, 2 and 2^64 − 1 before state changes.
- 16 unchanged HTOPT065 mixed-parameter refusals, checking both parameter orders and lazy state preservation.

All 8,976 complete request/response frames and 3,064 tensor snapshots were replayed, including exact request bytes and response ledgers. The pure audit recorded zero process attempts and zero Torch import attempts. Both phases exited 0 within their original 1,200-second limits, with empty stderr and both output EOFs.

The complete original root 144-case source package and pure reader are retained in `basis/`. This successor deliberately defines a new 88-case plan; it does not claim that the original 144-case matrix was rerun as part of this component. All case assertions are unchanged except choosing the protocol from the case. Complete forward/reverse source edits are included.

Use this directory's `restore.py` to verify the independently encoded boundary archive. A fresh `--output` directory reconstructs all 640 complete files and modes. The native and pure reports preserve their actual absolute input paths; the main workbench evidence contains the complete 3802 source and both images they admitted. The original 14/35 gates and whole-project qualification remain HOLD.
