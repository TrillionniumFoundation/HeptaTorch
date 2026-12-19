# Preserved first exact comparison: FAIL

The complete unchanged old3822 public diagnostic was restored and its 589 raw files / 3,132 frames replayed successfully. The strict fixed-Torch comparison then returned exit 1: 39 cases passed, 45 failed, with 363 reported differences. The only differing field in snapshots actually present on both sides is is_view: 81 held-ancestor observations. Six F32 cases stopped at the old opcode201 mutation refusal, leaving 18 expected Tensor snapshots absent and six Saved-version errors unobserved. These absent observations and refused operations remain failures, not numerical passes.

The report retains all 504 expected snapshots, all 7,056 fields, both ancestors, the complete original cases and fixed reference. The six original stdout/request/report files and the actual execution receipt are included without alteration. The old raw archive remains fixed at e48c89d4602f395e14e4f1daabd4834b0f2c647d; the complete ten-file fixed reference is at 4221aa1e2907897269fd5280251a892e0d61d2f7.

A later route investigation identifies 147/action6 as a detached Storage alias. Its is_view behavior cannot be silently relabelled as reshape; a corrected factory must use an actual reshape route and preserve both held ancestors. This evidence does not grant 3836 or original35/Owner qualification.
