# Tracked C64/C128 integer-copy static review

Candidate: 5b7afd40005f6eba604eaae935e4eebb0d189ce5, tools/current_runtime/complex64_integer_read_r47_v1.

Both complete-function inverses restore the exact before images. Each has one contiguous edit. The public edit changes only the source-set operand of the existing integer predicate. The internal edit supplies a strict graph check and checked address for tracked C64/C128 integer/bool copies, then rejoins the original 6,298-byte load/conversion/store tail.

## Executed scope

Only pure JavaScript scalar expressions were executed in a functions isolate. No host process, raw memory fixture, HIA whole-function execution, compiler, native client or Owner test was launched.

The exact finite boundary domain in INPUTS.json gives 43,320 public combinations: 72 new selections, all source 7/8, requires 1, target 1/2/9/10/11/12, rank <= 4 and mode 0/1. All 2,280 tested source 13 combinations are unchanged. The internal table contains 1,444 combinations, selecting exactly 12. Five abstract return values test each graph/valid predicate; six output-target paths, two component-width mappings and four bool-OR combinations are also checked. This is not execution of every shape or numeric conversion.

REVIEW.js parses the complete candidate bodies and rejects external-call dependencies in its pure scalar slices. SCALAR_EVALUATOR.js supplies strict u64/boolean arithmetic. BYTE_TOOLS.js is the exact identity implementation. Actual functions-isolate elapsed time was 2,583 ms; CPU time was not measured.

## Static findings

No concrete defect was identified within the twelve original cases named by the candidate. Exact target dtype, source rank/shape, output requires 0, modes 0/1 and bool OR are retained. Non-bool scalar integer conversions continue to use the original real-component path. Source 13 and all remaining body spans are unchanged.

Complete graph/local/dense/address helper bodies are included. Their recorded historical identities are not a new assertion about an unrelated latest runtime; integration must bind its actual parent. The address body also equals a bounded existing source-v5 read.

The strict internal graph validator covers its existing low-rank dense C64/C128 leaf and sum/multiply families. This review does not establish arbitrary named-view, strided, cast-kind or high-rank support. For empty count the original loop bypasses the per-element internal check, while the public normalization graph check still runs. This is a scope fact, not an asserted new defect.

## Complete records

INPUTS.json binds whole functions and exact JavaScript sources. REPORT.json contains scalar results, whole-inverse checks, static findings and limits. SCALAR_SLICES.json records parsed pure dependencies. Concatenate public table fragments in TABLES_INDEX.json order without separators to recover the exact complete JSON bytes; other tables are complete arrays.

SOURCE, cold, native, Owner and whole-function execution qualifications remain null. Numeric owns integration and actual native validation. No repository ref was modified.
