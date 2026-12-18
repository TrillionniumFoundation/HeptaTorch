# Public32 partial allocation failure, retry and input-first release

This fresh source-execution case uses the unchanged corrected 2908-function HIA source (2b7bf0b3) and the original Owner initialization of 64 slots and a 131072-byte pool. The inputs are a plain F32 rank-5 matrix and a low-rank F32 matrix. The first input intentionally has a larger physical storage extent than its logical eight values, leaving the original 524288-byte pool close to capacity after public input creation.

The target public opcode 32 actually returns capacity status 3 on its first attempt, after allocating result metadata. The failed trial contains one new Tensor row, one 144-byte geometry Storage row and its private Hold. Its geometry already contains the complete output shape and dense strides, while the new Tensor has no data Storage or Version. Its private allocation hold and incremented descriptor/incarnation counters remain in the failed trial.

The original transaction discards that trial. The same client request retries with a 1048576-byte pool and succeeds. The independent proof reexecutes the complete original clone_state function on the pre-call committed input state. Its complete 1223312-byte result equals every byte of the recorded retry clone. All 512 slot rows equal the committed pre-call rows; the failed error, growth hints, private hold and counter increments are absent from that clone. This explicitly verifies restart from committed inputs after partial allocation.

## Numerical and lifetime checks

The case has 11 complete client frames, 13 actual source entry attempts, 32 independently decoded whole state boundaries and 6 complete Owner observation phases. The two extra attempts are the first create147 capacity retry and the target opcode32 capacity retry. All 32 output values match the independent reference exactly.

Every input descriptor, Tensor/Storage/Version row, geometry byte and physical data byte remains unchanged through the failed trial, retry clone and successful result. Both inputs are released before the output; the complete output object and its values remain unchanged. Public stale-handle checks follow the releases. Final reclamation leaves only the original permanent descriptor-page Storage and Hold.

## Complete evidence and the retained representation refusal

raw-case.json is the first complete source-model result, with its full initial-state hex. The standard evidence reader initially refused that representation because it requires a shared complete-initial-owner.json reference. The HIA execution itself had already succeeded and its two target attempts were retained.

case.json changes exactly that single initial-state field to the standard reference after comparing all 305808 initial bytes. initial-reference-normalization.json contains the complete before/after field, exact position and both whole-byte inverses. Every other case byte is unchanged. No HIA or reader logic was altered and the HIA case was not rerun for this conversion. case-readback.json is the subsequent successful complete readback.

partial-allocation-proof.js is the complete additional checker. partial-allocation-proof.json includes its full source, complete original clone_state and so_state_size bodies, all original/failed/retry slot rows and the independently reproduced clone result. manifest.json binds every file.

For native replay, initialize the unchanged original Owner with the empty public frame from public13-owner131072-v1, then send the 11 current client frames in case.json. Internal retry attempts are not separate requests. This package records hosted HIA source execution and complete byte checks; a new native ELF, Python/Torch execution and current3204 integration remain unqualified here.
