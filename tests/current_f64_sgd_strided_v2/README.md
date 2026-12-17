# Strided F64 SGD: exact warning successor

This reference-only successor retains the full original 56 literal cases, 392 events, 168 backward calls, 168 optimizer calls, and 32 genuine Saved-version errors. All cases, original optimizer arithmetic, held-gradient observations, process supervision, the same mandatory nonblocking Oracle lock, and the complete P8 before/after reader remain unchanged.

The first actual capture completed every event, but the original strict stderr gate rejected a 549-byte UserWarning for shape [2, 1, 2, 3] with strides [1, 0, 6, 2]. That run remains FAIL and did not run the P8 after-stage. Its complete small records are preserved under the original namespace.

Only the actual backward call is enclosed by Python warnings.catch_warnings(record=True) and simplefilter('always'). Torch's C++ TORCH_WARN_ONCE is unchanged and never reset. Every WarningMessage field and formatted byte is recorded; unknown categories, messages, filenames, lines, geometry, fields, or source contents are rejected. The exact 549 bytes and three full installed Torch source files are pinned. Every case records their complete physical identities before and after. Complete warning readback requires exactly one actual warning across the unchanged full population.

The original strict process stderr gate remains empty. The old 537-byte empty-layout warning is not accepted by this successor. Source admission executes the original full source checker, verifies whole-file inverses and the original complete input-lock inverse, and runs 16 warning-metadata rejection controls. These controls fabricate only warning metadata fixtures, not numerical expectations or Torch observations.

The original v1 reference-derivation.json is retained as original evidence; warning-derivation.json adds the complete new wrapper/helper inverses. The original reference/report schema stays unchanged so all existing complete physical-reference predicates remain applicable. Event warning metadata and its whole source identities are additional required evidence.

No native or numerical qualification follows from source preflight. A new independent full capture and then full native/Owner/replay validation are required.
