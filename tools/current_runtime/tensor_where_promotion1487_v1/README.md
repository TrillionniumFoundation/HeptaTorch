# Inactive where promotion increment (1487 functions)

This text revision extends the two mixed dtype pairs observed in the original fixed48 reference: F32 with F64 yielding F64, and I64 with F32 yielding F32. The parent 1486 candidate, its 213-file observer, and all original48 observations are unchanged.

## Implemented boundary

The existing same-dtype branch is retained. It now records each input dtype in reserved context slots 56 and 176, validates each input cache using its own element width, reads the selected input at that width, and converts the selected word using the unchanged existing half_mul_cast body. Output allocation and store continue to use the result width. The converter's same-dtype branch returns the original word, including noncanonical Bool bytes.

The new helper is called only after all three inputs pass the existing no-AD rankN admission. It accepts only the two unordered dtype pairs above. The F32/F64 route uses the unchanged half_mul_result_dtype helper and requires result F64; the scalar-priority F32 result remains rejected. The converted input must have positive numel, be non-overlapping and dense according to the original rankN predicate, and have every element stride at most 1152921504606846975.

These restrictions are explicit. Upstream TensorCompare.cpp casts a changed dtype before TensorIterator layout selection. The frozen TensorConversions.cpp preserves exact strides of a non-overlapping dense input; other strided inputs receive infer_dense_strides. The new helper rejects that second case. The stride bound ensures the four- and eight-byte scaled values remain nonnegative signed64 values, so changing one operand's width preserves its axis ordering, ties, and zero strides in the unmodified layout comparison.

No intermediate Tensor is allocated. The existing context/output ownership and outer transaction rollback remain. Failure after allocation continues to require the original public Owner trial; direct entry has no new local cleanup guarantee.

## Evidence and limits

The complete old 1486 source is recovered byte-for-byte by removing the one added helper and restoring the two complete changed bodies. All other 1484 bodies and function order remain identical. The local fixed parser and SSA check inspect text only. No candidate HIA, compiler, native program, SOURCE gate, Torch oracle, or new numerical matrix has been executed for this revision.

Only original fixed48 rows46/47 are the planned promotion numerical observations. The existing 43 same-dtype comparisons and unsupported-domain records remain attached to the unchanged parent candidate. No numerical qualification transfers. Other mixed dtype pairs, changed non-dense input layouts, changed empty inputs, and weak-scalar F64-to-F32 outcomes remain outside this revision's accepted mixed-dtype domain.

The original where213 protocol plan must not be reused as though all its old mixed-dtype refusals remain correct for this candidate. A later separately reviewed qualifier must bind the changed acceptance branches and preserve the original48 source records. This package is an inactive implementation, not a numerical acceptance report.
