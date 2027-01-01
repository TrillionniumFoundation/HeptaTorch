# Final96 numerical checkpoint 1

The fixed final af72 source passed six complete, independent source-VM cohorts: 137,714 input rows and 530,930 top-level HIA calls. These include all 65,536 bit patterns for each of Half and BFloat16 (widen, round-trip with the original explicit NaN policy, readable-word admission, and finite classification), 900 products at each of F32/F64, 4,500 F64 fused multiply-add rows, and 342 original alpha/word guard rows. Every returned bit pattern matches the separately implemented exact-integer expectation.

All 44 full HIA functions and every static callee come from the actual complete113 af72 package, including the original rng03 Half conversion provider. All64 source gates and the unchanged14 limits passed before the numeric runs. The unmodified 7,092-byte original VM executes every HIA arithmetic callee. The integer IEEE module is only an expected-value calculator; it never replaces a HIA call. Its 75 explicit bit identities passed before any HIA cohort.

The first preparation rejected duplicate module-local names such as getw. Its full original failure is retained. The repaired preparation resolves a call in its actual unit and exported provider, then requires the reached numeric closure to have no ambiguous bare name. No HIA source or original VM was changed.

Each numeric cohort kept its original 90 CPU seconds, 120-second child alarm, 150-second outer deadline, 2 GiB address-space bound, nice19 and cumulative20M VM-step bound. There is no observed aggregate cgroup MemoryMax claim. Complete input/output streams, reaped terminal facts, full return and block-count traces, gzip proof bytes, whole ZIP and transport inverses are preserved, including all exact unsigned bit patterns. The original16MiB native image cap is unchanged.

This checkpoint executes pure scalar helpers. It does not grant public wire, Tensor/Owner, native application, or whole PyTorch qualification. Half/BFloat16 are tested through their original conversion and229 value/guard path, not reinterpreted as supported61130 dtypes. The remaining predeclared matrices and public mode-frame obligations are separate. No new Torch installation or execution was used.
