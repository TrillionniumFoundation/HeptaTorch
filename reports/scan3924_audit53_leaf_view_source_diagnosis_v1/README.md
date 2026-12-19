# F64 scan leaf-view audit tail

The original complete f64_dtype_audit performs its legacy view-state check after the current ranknmmad3128_audit_f64 has succeeded. A tracked genuine view has descriptor408=1 and flags664=3, so this later check calls f64leafviewad_requires_v1. Its complete selected helper retains numel <= 256, and its geometry chain retains rank <= 4. The sixteen actual failing cases are precisely the retained normal F64 leaf-view cases with numel297 or rank5, repeated for cumprod and cumsum.

This is a complete-body source diagnosis correlated with the retained Primary results. It does not claim a runtime branch trace or process-memory observation. All numeric and metadata comparisons remain exact; overall480 remains FAIL. The original desktop9e83 remains UNKNOWN.

The proposed narrow successor changes only this genuine_leaf_view tail: accept an explicitly requires-grad leaf view through the complete scanad3845_view_state, otherwise retain the original helper and rejection. Do not widen the old 256-element/rank4 helpers or remove earlier audit conditions. Root owns the new HIA implementation and its independent source/build/480 validation.
