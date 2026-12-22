# Combined audit and stale-view metadata qualification

This supplement records a new actual execution on the independently combined 36-unit source. It does not transfer qualification from either predecessor or to the current joint runtime.

The source begins with the exact metadata candidate `442b0f76...` and applies the separately published `f64_dtype_audit` call-target change. Full aggregate inverse checks commute to both original branches: removing that call-target change restores the metadata runtime, and reversing both metadata bodies restores the independent audit runtime. Relative to their common `0c00357a...` parent, exactly three bodies change and the other 3902 bodies remain identical. The 13 frontend files are exactly the qualified metadata frontend.

A new cold build executes 36 compilers and one linker under the unchanged fourteen limits. The actual ELF external-call count is 32767. The unchanged original 48-case plan, observer, comparison and two identical Torch captures are reused. All 48 native sessions and all 48 saved-frame replays actually execute. The replay observations are byte-identical. The actual run contains 10037 frames and 14179 commands.

Strict comparison remains FAIL with 31 passes and 17 preserved failures. All 48 lifetime checks pass. Every semantic field equals the preceding metadata candidate, including its eight repaired stale metadata fields. Remaining failures are fourteen high-rank F64 cases, two complex retains_grad cases and one F32 fill case. No expected field is dropped or rewritten.

The source transformation and qualification controller are included with its exact eleven-literal inverse to the earlier audit controller. The stored execution request and complete SDK result objects are losslessly archived; these are structured tool objects, not an assertion about HTTP wire bytes. The archive retains the original absolute paths as execution evidence and is not advertised as a portable entry point.

The parent metadata package contains the unchanged original science assets. This supplement contains the new complete candidate JSONL, complete reports and raw SDK archive. production_oracle_qualified remains false and all seventeen global gates remain HOLD.
