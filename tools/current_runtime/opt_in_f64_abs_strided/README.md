# F64 abs strided native extension

The only changed HIA function is opt_in_round_f64. Its existing geometry and layout selectors admit operation 26 in addition to 19–22; all remaining function blocks and all numerical word kernels keep their bytes. This extends valid F64 abs inputs to offset, gapped, overlapping, zero-stride, empty, singleton and rank 0–4 layouts through the existing integer_pointwise_layout, tget and taddr paths. F64 gradient construction retains its real status-5 refusal before unary execution.

## Source and execution contract

project.transform(parent) checks the previous function body and all 11 numerical/layout/dispatch dependencies. source_report(parent, candidate, True) verifies the complete source inverse and byte identity of every unrelated function, permitting composition with an independently admitted surrounding parent. The fixed standalone parent remains the original F64 rounding source cd433b08a378feb6d4e8cdf7705898c9da5e86c659a30ce198f6739f9ef8e7b0.

The qualification entry accepts --repository, --build, --rebuild, --parent-build, --parent-source, --install-report, --output and optional --composed-parent. Both complete cold builds must be admitted and have identical object inventories and native bytes. Run with the pinned CPython 3.12 CPU Torch environment and ATEN_CPU_CAPABILITY=avx2, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1.

Required actual execution is 260 abs layout cases; the full original 988 abs cases (637 F64 and 351 F32) on parent and candidate; 640 original F64 rounding/layout regressions on both images with complete byte-identical native frame streams; 24 original view-boundary observations; 27 additional controls; and one actual strided OOM followed by recovery. Original helper files and predicates are loaded by their fixed hashes and remain unchanged. Fresh Torch comparisons cover physical storage, logical words, exact output layout, input invariance, independent ownership and output lifetime after input release. All 11 original provenance checks remain mandatory.

RECOVERY.md records the exact fixture recipes and the loss of the previous volatile build evidence. This checkpoint contains recovered source and a source-checked qualifier. Native numerical qualification has not run, and no runtime pass or canonical completion is claimed.
