# Original twelve gradient-clear captures

This package performs a read-only binding of the original six gradient-clear
cases on each of the two clients in the completed R53 842-case run. It starts
no native processes, adds no cases, and performs no independent clear replay.
The original total remains 842 captures plus 24 page-cursor replays: 866 native
processes. These twelve captures are already included in that population.

The actual readback passed all twelve cases on source index
`6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5`
and ELF `b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6`
(16,764,928 bytes). The selected population includes rank-five Half and
BFloat16 casts and rank-one/rank-five complex64/complex128 casts in both
directions. The complete original case loop and declarations remain identical.

The verifier rechecks all 110 source files, the original 64-unit manifest and
14 limits, the complete successful 64-compiler/one-link record, the executing
controller bytes, both complete client packages, every selected frame and all
capture terminal records. It requires the exact expected gradient bytes,
successful gradient clearing, a resulting `None`, and the original successful
native ownership audit. Every input is read again before the report is written.

`evidence/REPORT.json` is the actual readback result. `evidence/PROCESS.json`
and its complete stdout/stderr record the verifier execution. The original
captures remain in the separate complete 842-case evidence archive; they are
not duplicated or counted again here.

The original outer v2 842 report remains `FAIL`: its status adapter recognized
only `PASS` and misclassified the successful `PASS_FINITE_INTEGRATED_QUALIFICATION`
680-case child. All seven original child groups succeeded. Root's separate v3
readback validates the complete 842 results. This focused verifier preserves
the original outer status and derives its twelve outcomes from the actual
original capture records, without altering any expected result.

Run `run.py` with Python `-I -S -B`, supplying the completed qualification
directory, source root and explicit source-index SHA256, native build directory
and explicit ELF SHA256, and a fresh separate output directory. It is a record
verification tool, not a replacement for complete SOURCE admission, full3043,
or the complete PyTorch compatibility contract.
