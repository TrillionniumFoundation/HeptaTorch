# Native nearest-even round: five-dtype execution evidence

The actual 851-function native HIA image passes 120 positive cases comprising
194,602 elements, including all 65,536 encodings of each F16 and BF16 dtype.
The same image passes five real address-space exhaustion/rollback/recovery
controls, the original 1,093-case common matrix with square backward, and the
original 3,648-case logical matrix. Two independent cold builds reproduce all
16 objects and the final ELF. Every suite passes the original eleven locked
Torch provenance checks. The exact source, executable, all source partitions,
objects, compiler/linker snapshots, reference records, full native wire journals,
owner snapshots, original fixture failure and independent parent-status probe
are included. Every archive member and original mode was read back and checked.

The first qualifier completed its numerical cases but incorrectly expected
status 7 when the original F32 parent returned status 4 for unknown operation 27.
Its raw failure and original source remain. The successful qualifier requires
the five independently observed parent statuses. No numerical oracle or native
kernel changed to make that correction. The first projector's docstring-only
version is also retained under its actually recorded hash.

Scope: decimal places zero; no autograd; canonical row-major strides with valid
offsets; rank zero through four; the explicitly observed locked AVX2 BF16 NaN
encoding. This is not full schema, derivative or PyTorch completion credit.

Verify with `tools/current_runtime/unified_cpu/verify_evidence.py --directory
THIS_DIRECTORY`. The complete source and reproduction commands are in
`tools/current_runtime/opt_in_round_rne/README.md`.
