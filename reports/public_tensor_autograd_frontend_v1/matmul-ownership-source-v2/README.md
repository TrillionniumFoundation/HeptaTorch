# Public Tensor matmul ownership source integration

This candidate extends the existing public Tensor autograd namespace. It keeps the fixed main3777 HIA source, Owner, native image contract, original Session transport, and append-only request journal unchanged. The public API adds the existing native public32 matmul and public93 retain-grad paths; Python does not compute tensor values or gradients.

## Getter reference ownership

The original ordinary public91 path returns a canonical publication. The selected kind25 matmul path can acquire another public reference when it returns an already published gradient. The frontend adopts a newly returned handle once. When its live wrapper already exists, it returns that wrapper and balances only the newly acquired native reference with one public41 request. It does not close or unregister the existing wrapper.

A weak reference can expire after the initial release-queue drain while the getter exchange is in progress. The repaired existing-handle branch validates the cached wrapper inside a try block. A validation exception on the selected path still makes exactly one balancing attempt. If that attempt also fails, the validation exception remains primary, the cleanup exception is attached as an exception note, and the original balancing helper poisons the Runtime. Subsequent operations fail the existing open gate before any further native request. The queued release for the old wrapper remains intact. The canonical getter does not take this balancing path.

## Complete regression plan

The original 8 baseline cases and all 28 published autograd cases are preserved. Four matmul cases add the original rank-two calculation and refusal path, retained-gradient repeated reads and clearing, public-wrapper closure and garbage collection with a new generation, and retained accumulation with an independently held old gradient. The complete plan is 32 autograd cases, 408 actions, and 220 captures per image; the independent fixed Torch reference receives the same entire fixture. All 16 host refusals and native status expectations remain explicit.

The method-level controls are labelled non-native. The original eight controls are unchanged. Two additional controls use an actual Python weak reference and the production release-queue callback to expire the cached wrapper during a labelled exchange fixture. They verify the primary exception, cleanup note, exact one balancing attempt, queued original release, unchanged handle map, and poisoned state when cleanup fails. These fixtures construct no Runtime, Session, Owner, or mathematical tensor and never claim native numerical coverage. Their actual Python execution is still a future CI step.

## Source composition and provenance

The package preserves the held first matmul draft, the complete expired-weakref source repair, both original Runtime/journal edit orders, all forward and reverse source edits, and the narrow source-reader corrections made during review. The final source recipe starts with the complete original signed-zero parent and applies the fixed dtype prerequisite publication before assembling matmul. A second order updates only the dtype prerequisite identities and workflow pins after matmul; both orders must produce byte-identical final files. The current dtype route repair and its regression controls are not overwritten.

All 33 production files, all 32 actual parent files, the complete native/reference fixtures, the two original journal composition branches, and the complete final reverse ledger are bound by full byte counts and SHA-256. The same 57-step workflow remains. The dtype prerequisite pin map and the autograd source pin map bind their complete current bytes. Resource limits, original HIA/Owner interfaces, native frame bodies, numeric predicates, and original refusal predicates are unchanged.

## Qualification boundary

The hosted source replay is evidence of source composition, exact identities, planned arithmetic, and lifecycle checks only. This delivery does not execute Python, HIA, native code, or Torch. It does not claim that the race or a leak was observed in a real native process. Original failed runs remain failed. Actual native and reference reports from the new workflow are required before assigning the new API qualification. No canonical/default registry, global coverage count, repository ref, or workflow dispatch is changed by this source preparation.
