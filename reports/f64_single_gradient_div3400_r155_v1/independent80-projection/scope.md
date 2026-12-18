# Independent single-gradient division 80 projection

This pure-data review starts from all 48 unchanged original division cases. It excludes exactly shared-parent cases 18–25, then projects each remaining 40 cases to left-only and right-only gradients. All original physical tensor bytes, shapes, strides, offsets and other data remain identical.

Only left-only cases 36,39,42,45 change their Saved-error event into backward_after_unsaved_mutation, with seed_index=1 and retain=False. Cases 38 and 44 mutate both operands, so their right-Saved error remains required in both projections. The independently counted plan contains 80 cases, 240 events, 204 backward attempts, 20 errors, 24 mutations and 12 releases. Eight released no-gradient subject positions require preserving the original collector's None result; any native last-snapshot check must be separate from new reference observations.

The complete 80-row table includes both each original case and its projected control fields. Original id/name/scope labels are retained in this comparison table; it is not a runnable replacement case file. These are planned denominators, not actual numerical or current-image results. No Torch, native image or runtime observer was executed, and no floating-point expectations were calculated.
