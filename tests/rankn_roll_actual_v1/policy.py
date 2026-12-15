"""Corrected native scope, kept separate from the immutable collector's old profile tags."""
INLINE_MINIMUM = -(1 << 62)


def classify(row, original_profile):
    """Classify native limits after the exact CPU wrapper's signed-SymInt admission.

    The old source-only profile tagged signed subtraction overflow. In this
    fixed CPU build, every such frozen input first fails non-owning SymInt array
    conversion. Its original Torch error and original profile tag stay intact.
    """
    rejected_indices = [i for i, shift in enumerate(row["shifts"]) if shift < INLINE_MINIMUM]
    reasons = list(original_profile["reasons"])
    if rejected_indices:
        reasons = [reason for reason in reasons if reason != "upstream-signed-subtraction-overflow"]
    return dict(supported=not reasons, reasons=reasons,
        wrapper_argument_refusal=bool(rejected_indices), heap_symint_shift_indices=rejected_indices,
        basis="fixed CPU wrapper admits signed inline SymInt values before Tensor kernel; original collector profile retained separately")
