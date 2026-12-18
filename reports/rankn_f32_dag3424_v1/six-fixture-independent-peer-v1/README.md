# Six fixture independent mathematical review

The complete six-fixture generator, field derivations, physical input bytes, references, and original finite verifier were replayed. A separate BigInt polynomial coefficient implementation recomputed all 68 forward values and 88 required-input derivatives. All full shapes, values, and little-endian F32/F64 reference bytes match.

The two shared-internal cases have total multivariate degrees 5 and 6. Each separately varied required input coordinate has degree at most 2. The exact Richardson identity is valid for these coordinate polynomials; there is no total-degree-at-most-four assertion.

Original17 case15 remains a refusal fixture with expected error7. F64 case16 is byte-identical. The deep Saved mutation reference is the pre-mutation mathematical graph; it does not prove public201, backward error6, rollback, or final Owner reclamation. Those need separate application evidence.

Replay the complete program using the immutable inputs in review.json and compare the entire result. No HIA VM, Python, native binary, or Torch ran in this review.
