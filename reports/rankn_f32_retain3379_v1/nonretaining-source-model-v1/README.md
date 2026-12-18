# Current3390 non-retaining matmul source regressions

Five complete original cases are published: left inner matmul, right inner matmul, two distinct inner nodes, reversed inner-node creation order, and the same inner node on both outer edges. They execute 536 public commands through 541 original entry attempts and retain 273 complete source states. Each case observes public94 returning zero without calling public93. Both original backwards pass; held gradients survive clearing, a subsequent freed-graph backward returns original error7 without changing the whole Owner, and all public live nodes are released.

Every original fixture and independent reference remains fixed. Cases01 through04 have complete independent data reviews covering every recorded state, original entry attempt, request, response, committed Owner and all tensor descriptor words. The review compares every actual leaf-gradient byte string with the fixed independent reference. Cases03 and04 add reverse creation order and shared-inner fan-out coverage. All numerical and ownership assertions remain unchanged.

The complete data auditor and its seven explicit identity/schema/label adaptations are included with whole forward and inverse derivations. The published auditor now uses exactly the 17782 bytes named in its derivation and the complete-case review, with no extra trailing byte. The complete case locator directory includes all original report and execution-receipt identities, including ordered parts for larger reports. The full source runner and independent-reference fixtures were published with case00.

Large reports are received through ordered complete parts with both whole SHA-256 and Git blob SHA1 checks. The original case02 whole-blob transport failure remains recorded; no report content is shortened to obtain a pass.

Twelve original cases remain unpublished in this index. These are HIA source-model results. Python, native and Torch execution remain false for these numerical cases, and overall qualification is HOLD.
