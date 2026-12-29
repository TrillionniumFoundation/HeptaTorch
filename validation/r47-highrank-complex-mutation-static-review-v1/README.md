# High-rank complex mutation static review

Parent INDEX Git e979a3e77fc84779c36f4a079f950d1540ad32dd. The candidate is the exact three inverse blobs in INPUTS.json; no new whole-runtime admission is asserted.

## Result

Complete forward/reverse reconstruction passes for complex_fill_v1, native_half_cast_fill_audit_r47_v1 and native_f32_nograd_fill_admit_v1. Signatures and all 63 static call statements are byte-identical. The edits add 12 assignments, zero blocks and zero callee symbols. Every surrounding byte is retained.

The actual JavaScript-only run completed in 3,266 ms (functions-isolate elapsed time; CPU time not measured). No host process, raw-memory fixture, HIA graph/Owner execution or native program was launched.

The 21,888 finite boundary combinations compare all three selectors before/after. Complex-fill selections change from 6 to 14; the eight added boundary rows are only dtype 7/8, rank 5..64, requires 1, kind 43, view 0. The original rank<=4/kind64162 route remains. Audit selections change from 52 to 56 and no-grad high-half selections from 20 to 24; both add only the same four dtype13 high-rank/plain/tracked/leaf boundary rows. All old selector choices are retained. These are scalar selector counts, not actual native case counts or whole-function return results.

The 1,920 abstract gate combinations preserve no-grad, live, graph, Owner and state-status expressions. The no-grad wrapper retains its original nonzero live predicate, while complex fill and audit retain exact live==1. Abstract return values 2 and u64_max do not assert that a real validator returns them. Forty graph-marker rows and 32 lane-format boundary rows also pass. Full tables and exact domains are retained.

## Four original failures

The supplied complete DIFF contains cases 2874/2876 (ranks 5/6 input mutation, status7) and 2875/2877 (ranks 5/6 output mutation, status5). All four are C32-to-C64; their original forward structures equal their expected forward structures. The input cases map to the C32 leaf audit/no-grad changes; output cases map to complex-fill kind43. CASE_MAP.json retains all 112 original difference paths. No mutation was replayed, and the case JSON no_grad field is not substituted for an actual HIA mutation parameter.

## Scope

The C32 named-view kind44/view1 route is not added. Existing half kind44/view1, high cast-kind43, low-rank, untracked and FP8 paths remain unchanged. Audit itself retains its graph check; Owner/no-grad enforcement remains in the existing outer admission. The complex-fill address preflight, lane-format/version gates, two-lane write order and final version commit are unchanged source, not newly executed graph or mutation proofs.

REPORT.json and INPUTS.json preserve exact identities and limits. REVIEW.js uses only pure dependencies of the complete parsed functions and rejects calls inside scalar slices. SCALAR_EVALUATOR.js and BYTE_TOOLS.js are the exact supporting sources. Concatenate selector fragments in TABLES_INDEX.json order without separators for the complete JSON table; other tables are complete arrays.

Whole graph, Owner, SOURCE, cold and native qualification remain null. Root owns publication and Numeric owns physical/native integration. No ref was changed.
