# Shared HIA word getter

The complete runtime `getw` body now reuses the existing eight-byte `so_uget` implementation. It first calls the unchanged `object_address`, subtracts the existing storage base with u64 wrapping, and passes that relative address to the unchanged getter. Its public signature is retained. The original getter is 795 bytes; the new complete HIA body is 329 bytes. This is an additional change on top of the checkpoint139 storage-word and view-cursor candidate.

## Source equivalence and actual model execution

The complete symbolic checker preserves the arbitrary original `object_address` return and post-call Owner state. Both bodies perform the same common call first, read the same eight addresses in the same order modulo 2^64, and return the same 64 bit dependencies. Thus the same common-call trap or first bounds failure is retained. The entire dependency closure of `object_address` is unchanged and cannot call `getw`; the shared `so_uget` body has no calls. All checked shifts are in range. Three complete, type-correct HIA mutations are rejected.

The unchanged original VM executed both complete 205-function closures for all 289 original cases in 35.451247 seconds. The complete proof retains all 431 input/output containers, 58 first-trap cases, 152 write cases, ordered memory events, and ten original view mutation refusals. Another 112 direct getter cases and three valid HIA getter mutations were executed.

The new helper introduces 42,978 actual internal calls. The recorded raw call trees retain those calls. Expanding only the new pure `getw -> so_uget` frames gives exactly the original ordered call arguments, returns, traps, Owner aliases and memory-event positions for every case. Model instruction counts change from 9,528,845 to 6,736,527; these counts are not a native performance measurement.

The complete proof is 13,599,582 decoded bytes, stored losslessly as all fourteen parts of a 6,253,391-byte gzip stream in `model-transport/`. The complete original parent proof, both whole closures, original VM, full symbolic execution and all mutation observations are also included. The original model's 60-second CPU, 90-second wall, 1 GiB address-space and 12,000,000-instruction per-case bounds remain unchanged.

## Actual fixed-compiler result

The original source checker accepted all 4,482 functions in the original 64 units with all fourteen original limits. Only `getw` changes relative to the parent candidate; the other 4,481 runtime bodies remain byte-identical. The separate private getter in the pinned `rng03` support unit is untouched.

The original 729,088-byte compiler completed `scan3920v1_00` in 0.961098 seconds, returned zero, and produced complete stdout with empty stderr. Its executable text decreases from 332,528 to 331,864 bytes, a measured reduction of 664 bytes. The entire 365,888-byte ELF object is preserved in `native-diagnostic/scan3920v1_00.object.json`; its SHA-256 is `6e0752c9d63302cfa1e083d09a559ae7de0b82e92fb5960ea4fd2825489990d3`.

This single-unit diagnostic does not include linking, a fresh complete 65-process build, machine64 qualification, aggregate-memory admission, or application execution. The final combination still needs those original gates.

## Reproduce the source checks

Copy `source/`, `parent-transport/`, `CHECK_SYMBOLIC_V2.py`, `CHECK_MODEL.py` and `RUN_MODEL.py` into a fresh private directory. Do not copy their existing output files. Run `python3 -I -S -B CHECK_SYMBOLIC_V2.py`, then `python3 -I -S -B RUN_MODEL.py`. The second command verifies the complete parent transport and runs the unchanged original VM under the recorded bounds.

`PREPARE.py` and `COMPILE_UNIT.py` preserve the actual original workspace bindings and complete input hashes. Replaying the native diagnostic additionally requires restoring the exact parent source package, parent two-unit candidate, and pinned compiler at those recorded paths; those inputs are preserved in the prior checkpoint packages.

The first symbolic checker stopped with a Python syntax error before executing the model. Its entire original source, corrected version and recorded failure are retained in `SYMBOLIC_CHECKER_REPAIR.json`. All original qualification denominators and production acceptance states remain unchanged.
