# Half/BFloat16 Adam admission and arithmetic preparation

This additive package preserves the actual existing-API boundary and the failed fixed-Torch reference process. It does not enable a new optimizer dtype.

## Actual existing public API observation

Session 58832 completed all 12 lawful Half/BFloat16 Adam/AdamW constructor cases using the exact F64-inline client and fce3 native image. All 12 returned the existing NotImplementedError restricting Adam to F32/F64. The report contains 884 public frames and 24 public Owner audits. Parameter/gradient state and identities remain unchanged. This is a passing boundary observation and an open compatibility blocker; no low-precision HIA Adam update executed.

## Original reference failure

Session 23068 terminated by signal 9. Its supervisor observed 43.215865 child CPU seconds and 63.913788125 elapsed seconds, true stdout/stderr EOF, reap, and complete descendant cleanup. It recorded no timeout, no issued kill, and no supervisor error. All 12 per-case files and 108 stage observations were written, but the final REPORT.json and final complete-site readback are absent. The original batch remains FAIL. The signal sender is unknown; the available unbaselined host OOM counter cannot establish OOM attribution. No rerun or substitute terminal is claimed.

The fixed installed Torch version is 2.15.0+cpu at commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Its original source/license copies and six complete fixed upstream CPU sources are included.

## Complete source observation

The read-only v3 context reader actually read all 64 source units and extracted 336 complete functions from the separately fixed 8b83 high-rank F64 source package. It exited zero under its original 10 CPU / 15 wall / 256 MiB bounds. Its full 1,286,885-byte context binds every unit, source/profile, function body, call set, and complete rounding provider.

The old native boundary uses fce3, while the read-only source context uses 8b83. These are distinct identities.

## Prepared HIA arithmetic

prepared-arithmetic-v1/ADAM_LOWP_ARITHMETIC.hepta contains six explicit HIA draft functions for low-precision round, lerp, square, denominator, update, and decoupled decay. They spell out intermediate stores/rounding as separate operations. They are not integrated into any runtime, have not passed a source parser, VM, compiler, or native numerical check, and confer no implementation qualification. Scalar/vector contraction, epsilon conversion, and materialized-layout treatment still require exact confirmation. The draft does not widen admission or redirect any existing F32/F64/RMSprop path.

The next integrated candidate must add explicit 2-byte load/store and typed moment/zero wrappers, preserve F32 step and exact moment dtype agreement, and retain all existing identity, ownership, shape, and version checks. Shared RMSprop dispatch, global dtype predicates, and shared counts remain unchanged.

## Custody and limits

All payloads in the delivery ledger are complete immutable Git blobs with exact byte/SHA256 pins. Original native12 per-case I/O still needs a complete carrier once the execution environment is available; the selected original reports and terminals here do not claim that carrier. The complete failed Torch12 process outputs and fixed-source copies are included. No main/ref write, new CI, damaged Owner, malformed wire, production default, cap change, or resource-qualification transfer occurred.
