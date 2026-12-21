# Single mutable-buffer MSE queue repair

This is a two-function SOURCE component for the current 3997 image. It does not modify the fixed compiler or any published 3991/3963 ancestor.

The complete current 64-unit census found one caller of mse_f64_v1_run: mse_f64_v1_backward passes run_s twice. The original compiler instruction call path invokes loan_call; that function rejects two resource arguments with the same capability root when either argument has type mutbuf (7) or another mutable/owned resource type. The initial discovery pass does not grant admission: later semantic phases enable the original capability checks.

The private runner's second buffer only accesses the trace in the same state arena. The repair removes that parameter and its CFG transfers, changes its three uses to the retained state buffer, and removes the repeated caller argument. All 75 runner operations retain their order, scalar operands and memory addresses under the proven same-buffer caller condition. The public backward ABI is unchanged. There are 21 whole-line runner edits and one whole-line caller edit, all with complete inverses.

The source review checks 37 actual callee ABIs and every affected CFG edge. The bounded NON_NATIVE model executes the complete selected compiler-authoring functions in JavaScript; the original duplicate call records error 62, while the repaired argument vector does not violate this predicate. Ten discriminating cases retain same-root alias rejection, read-buffer sharing, scalar duplication, dead-resource rejection and first-error retention. These are not native compiler or Owner executions.

Actual 95da run 50880203201, job 157061691413, remains FAIL. Its complete log identifies main_callforward_3908_v1_49 as the refused unit. The compiler stdout has not been recovered; this package does not claim the actual first diagnostic was 62. Full corrected 64-unit graph/ABI integration and a new native run remain separate obligations.

Replay entry: load replay.js and call replaySingleMutbuf(fixed,U,G,readSource). Each callback must return the whole UTF8 source for the fixed repository/blob pin. Capture complete_result_raw before comparing it byte for byte with complete-finite-review.json. The author replay used 13 complete verified source callbacks and matched the full 155629-byte result. It did not re-read or rerun any actual job.
