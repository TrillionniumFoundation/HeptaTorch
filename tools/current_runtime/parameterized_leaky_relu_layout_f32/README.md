# LeakyReLU overlap contribution layout

This independent successor starts from the complete frozen 1009-function source.
It changes only the graph62 owned-contribution layout description and the existing
preserve-target reservation predicate, and adds one private input-first layout helper.
The complete LeakyReLU backward kernel and phase-selection function are unchanged.
The production admission reconstructs every original1009 byte before any numeric gate.

The predecessor was actually observed to differ from fixed PyTorch on three shape
(33, 3), input-stride (0, 1), seed-stride (1, 33) overlapping-view cases. All three
failed the complete root-gradient comparison after the earlier forward and retained
checks. Those captures remain in the separate selected-v1 evidence directory.

This checkpoint is source-only. Neither a cold build nor the full inherited 9672-case
matrix is claimed by this README. Later actual results must be separately bound to
the sealed source and real native executable; no earlier numerical PASS transfers.
