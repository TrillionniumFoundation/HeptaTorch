# AVX2 last-axis F32 Softmax sum order

Status: PASS_SPECIALIZED_NATIVE_REDUCER_WITH_ORACLE_NAN_BIT_DIFFERENCES.

This independent successor freezes parent da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9 and produces candidate 4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf. It changes softmax_group and softmax_forward_group, adds native_softmax_sum_lane and native_softmax_sum_avx2, and preserves the other 1231 complete bodies. project.py verifies the exact 1233-function parent and full byte-for-byte inverse; the candidate has 1235 functions.

The last-axis graph-20 reciprocal path now uses the pinned AVX2 eight-lane summation order, including live-tail updates and the 0+4/1+5/2+6/3+7 horizontal tree. Sizes below eight use the scalar order beginning at the first value. The empty internal extension returns positive zero. Nonlast-axis, LogSoftmax and backward source paths are unchanged. Complete primary source at PyTorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e is retained as official/functional_base.h.

The model checks all 12567 pinned Torch installation members before and after, with explicit AVX2 and one thread. All 15 finite Softmax arithmetic regressions match actual torch.softmax bitwise; the old sequential sum fails 11. These exercise actual HIA math functions, not a full native Softmax operator.

The 547 raw reducer cases include every size 1..33, 40/48/63/64/65/96/127/128/129, empty, cancellation, subnormals, signed zero, infinities and quiet/signaling NaNs. 383 match a transcription of the published reduction topology using pinned Torch elementwise add bitwise; 164 NaN payload/sign comparisons differ. This auxiliary oracle does not execute the actual inlined Softmax vector reduction, and some raw inputs cannot occur after Softmax exponentiation. These are NOT 164 proven full Softmax failures. Parent addf remains frozen.

The actual native reducer dependency closure, with unchanged production bodies, matches the actual-HIA model on all 547 frames. Both modified forward callers compile with exact dependency declarations but are not yet natively executed. A test-only step/close driver supplies raw-buffer inputs and 32-byte deterministic replies, as required by the session adapter. The native ELF SHA256 is 533b229845afd1958d9d6da45a20607583e980ebada41b1cf406224586288017 (24576 bytes). Native job 1a26503ccf5-10ced-8f54 succeeded with exit 0, empty stderr and both EOFs.

evidence/qualification-summary.json gives the explicit qualified status; all original reports remain unmodified. evidence/index.json binds reports, scripts and complete raw native artifacts. Old finite failures, the first parser failure, the missing-close linker failure, and the four-byte-reply transport failure are retained.

Reproduce source with project.py --parent-source EXACT_PARENT --output FRESH_DIR. Run qualify_model.py with the pinned oracle Python -I -B, ATEN_CPU_CAPABILITY=avx2, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1, --workspace and --output. It holds the strict-oracle lock. Run qualify_native.py with pinned base Python -I -S -B, --workspace, --model-report and --output. The native stage never imports Torch or substitutes a C/C++ numeric kernel; compiler/linker/ELF run with empty PATH.

This is specialized kernel qualification. It does not qualify a complete 1235-function native runtime, original800 ancestor reruns, owners, Saved aliases, backward, higher-order derivatives, arbitrary dtypes or the complete PyTorch surface.
