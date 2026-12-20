# Exp arithmetic source profile

This is a new source profile derived from the complete original3908 call-forwarder source. It has no inherited native image or native qualification.

The only changed complete function body is expf. Its first870 bytes, including the original NaN, signed-zero and cutoff branches, are unchanged. The finite branch calls the original widen32, trans64_2448_exp and narrow64 bodies. The source aggregate preserves all3908 definition names, full typed signatures and definition order. The original three failed finite expectations and the rejected one-module cycle remain separate immutable evidence.

The complete original DFS is recomputed. Nineteen original whole definitions are relocated without editing their bodies. The core module order is00 through18,61, then19 through60, with the original RNG first and Owner last. The resulting six changed module texts are02,19,34,35,60,61; the other58 whole units are unchanged. Unit02's scale2f order changes because its original expf edge was removed. The new full source has43561 calls and32729 cross-module calls, still strictly below32768. All original64-object, packing, SSA, typed-call, module-DAG, per-object, image and machine-stack requirements remain mandatory.

Run with CPython3.12 and the original producer input tree:

    python3.12 -I -S -B tools/current_runtime/main3908_exp_source_v1/prepare.py --producer-root REPOSITORY --output FRESH_DIRECTORY_OUTSIDE_REPOSITORY

The preparation runs the unchanged3908 parent preparation, including its unchanged3884 ancestor. It then reconstructs the repaired aggregate, checks every original body and ABI, invokes the original structural and SSA checkers on all3936 scoped functions, emits all64 new-profile modules, and invokes the unchanged original builder in check-only mode. It saves complete reports and failures with ordered900000-byte report pieces.

Only bounded SOURCE mathematical checks exist at this stage. No CPython source gate, compiler, linker, native application, Torch reference, actual ELF relocation check or machine-stack check has run for this source profile. All17 existing expf call sites in16 complete unchanged callers are bound; actual caller regression coverage requires the new-image gates. The original image, source-only reception, and finite arithmetic proof cannot substitute for those results. Full binary32 correct rounding is not claimed, and no numeric tolerance was changed.
