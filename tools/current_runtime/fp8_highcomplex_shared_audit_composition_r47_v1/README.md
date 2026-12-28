# FP8 and high-complex shared audit function

This source reconciles the one overlapping HIA function in the FP8 and high-complex38 candidates: `native_half_cast_fill_audit_r47_v1`. Both candidates start from the same complete 5,782-byte function in the exact ef9b parent. The getter32 change set does not overlap either candidate's modified function names.

The high-complex edit admits the existing dtype range 5 through 8 in the high-rank half/complex branch. The FP8 edit adds the low-rank dtype14..17 leaf path after the original selected-complex branch. That new path retains its full rank, dtype, requires-grad, history and flag checks and calls `normalization_cast_fp8_leaf_r47_v1`; the complete helper remains part of the FP8 candidate.

The three exact edit spans are disjoint. Applying high-complex to the complete FP8 body and applying FP8 to the complete high-complex body both produce the same 6,800-byte function, SHA-256 `eec8b45375f2e7efff736508a773fa0988525bc41d83ff56eb5e415fe06fb819`. Root checked every unique forward and reverse span, both full candidate endpoints, both paths back to the common parent, and the unchanged typed signature.

`COMPOSITION.json` retains all four complete function bodies, the original three edits, full source-spec identities and the exact function-name intersection. `native_half_cast_fill_audit_r47_v1.hepta` contains the complete combined function for later physical-unit integration. It is a function source fragment and needs the original unit declarations and the FP8 helper; it is not an independently linked executable.

This is complete function-level composition, not a complete runtime qualification. The three combined change sets affect 76 existing functions and introduce the one FP8 helper; full physical-unit/import, aggregate, client, SOURCE and original65 checks remain necessary. Existing bounded FP8 or numerical results are not transferred to this combined source. In particular, the original high-complex38 Owner gate is still incomplete. Keep all original negative controls and compare any newly admitted behavior with its frozen reference records when integrating.
