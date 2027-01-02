# Half/BFloat16 clone: first leaf-gradient version

This is a source-only, one-body follow-up to the actual 3714 clone44 run. The original job 1a2d7b4f4d8-2493-2ef1 remains FAIL: 32 of 44 cases passed, all 132 stages completed, and exactly 12 comparisons differed. Every difference was backward $.base_gradient.version: actual 0, reference 1. All 44 sessions completed ordinary close and all 132 public53 checks succeeded.

The patch changes only normalization_cast_backward_r46_v1. After the existing complete graph and clone validation and the existing step/copy path, a kind17 same-dtype Half/BFloat16 clone with a rank0..4 kind0 parent passes layout flag 1 to the original loop. Other parents retain the original flag. The added block calls only the existing dptr/getw providers and does not mutate Owner state.

The unchanged normalization_cast_capture_r46_v1 first checks gradient_binding. Its first-binding path creates a gradient with the original copy/allocator, then uses the existing bounded bump_version and assign. The existing-gradient path does not receive this layout flag and keeps its original version_can_bump/add/bump behavior. The new predicate has no nonempty restriction, so it also selects an empty plain leaf. Retained nonleaf and view parents retain the old flag and their original scatter path.

Source independently checked the complete target unit against the 12b5 parent: whole before body, full unit identity, ABI and single-hunk inverse match. Source owns the forthcoming combined113 SOURCE gate with its mean seed fix and Precision's separate mean case4 fix. This delivery does not claim that combined source, VM, native, or a new reference has executed. It leaves the no-argument Python clone method unchanged.

The 25-check V8 review inspects complete source bodies and the already completed original report. Its first preparation attempt incorrectly compared the wire_errors array to numeric zero; that error, old checker, one-edit correction, and complete text inverse are preserved. No HIA or Owner mutation occurred in those checks.
