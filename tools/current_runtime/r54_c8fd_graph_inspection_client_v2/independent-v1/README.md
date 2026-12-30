# Independent review of current graph inspection boundaries

This review binds the current 110-file source package and the original matching client to the exact two-edit candidate 197457 / 1879d3bb348b6b48d0913a889368a8f8b785ca8a568bb0a0f29aa96d558109d0. It does not grant a new native, original3043, or SOURCE qualification.

## Determinate findings

The complete original finish_command calls graph_collect_since. The latter first drains its queue and then performs its post-release scan. A post-release tensor_row_release can enqueue an older parent after the queue loop has finished. Therefore finish_command alone does not establish an empty queue. The independent source-control test preserves this counterexample and its explicit release cut.

The complete publicinspect_ua_entry_v1 has an additional successful-boundary cleanup: after the command and to_view_sync_requires, it checks state[3968] and, when nonzero, calls graph_collect_since with floor equal to the current state[8]. With valid Owner layout and the unchanged release closure, no new node is allocated during this cleanup. The final post-scan range is consequently empty. Successful queue processing reaches an empty head before that call returns. The complete source inventory contains 586 GC-reachable functions, 205 view-sync-reachable functions, and 588 in their union; all callees resolve within the exact 4470-function runtime. The write inventory is evidence for manual memory-domain review, not an automatic arbitrary-state alias proof.

to_view_sync_requires writes only the selected view descriptor's requires_grad word at +32. Its complete to_view_base_node dependency requires the selected root to have flags[664] = 0 and view[408] = 0. Thus a successful repeat scan reads unchanged root state instead of depending on a previously scanned view. The local source interpreter checks both base-requires values, exact repeated-memory equality, and rejection of the two invalid root-view cases.

For an already valid, successfully quiescent public boundary, the reviewed mode4/mode6 inspection paths perform no graph publication or release. The common command cleanup has floor = end and an empty incoming queue; the view scan is idempotent on that state. This is a conditional liveness result. The common entry does mutate scratch fields and may write the same requires_grad value; it is not a general no-write operation.

The candidate recognizes only a complete 96-byte HTINSP01 body, count/profile/size words (1,96,1), opcode96, mode4 or6, and five zero reserved words. It freezes bytes-like input inside the existing owner gate. Query7 actions2/3 and every other profile remain on the original synchronization path. Reentrant inspection during an active owner sync still invokes the original sync callable and requests a rescan.

## Required failure boundary

The source-level error path skips the successful view-sync and queue-drain path, and the original NativeSession retains an open session after NativeError. This review has not established rollback of every failed public native frame. Consequently the unconditional v1 mode4/mode6 bypass must not be justified by assuming every preceding call was successful.

The author is preparing a separate clean/dirty boundary gate: initially dirty; any operation, sync, or direct probe failure leaves it dirty; a subsequent successful operation must execute the original full sync before clean status is regained. The gate must also detect nested observed/probe calls during the outer operation. A captured old_clean=True alone is insufficient if a nested failure is caught by a callback or finalizer before the outer inspection returns. The later candidate and those negative cases require a separate exact-source review.

## Actual local checks

The complete production Python classes and unchanged NativeSession wire parser ran ten independent tests under the original NoEffects guard: mode4/6 success, query7 action2/3 full synchronization, parsed NativeError, nested release from the real transport event hook, mutable-input conversion reentry, expected-opcode conversion reentry, last-owner finalization with nested inspection/rescan, and closed-session cleanup. Transport _write/_read and backend liveness are explicitly synthetic. No native process or HIA ran in this test.

A second local checker interpreted complete pinned HIA function bodies in nine cases. It checks floor=end with no writes, recursive queue draining, the deferred post-release queue counterexample, the public-tail second drain, a failing-release negative, two idempotent view scans, and two invalid-root refusals. Release/geometry cuts are individually recorded. Sixteen executed function bodies are preserved in full. Synthetic fixture reachability from a valid public native sequence is explicitly not claimed, and the entire HIA closure was not executed.

A third read-only source-binding check matched every member of the 110-file archive, all 4470 function offsets, the full source excerpts, all 19 local results, and the complete GC/view-sync closure inventory. The candidate's two whole-source edits were independently replayed forward and backward with every intermediate full-file pin checked.

The first Python test invocation without -B was refused by the original NoEffects guard when CPython attempted to create __pycache__. The unchanged test then passed with python -I -S -B. The observed invocation correction is retained without reconstructing an unavailable original tool response.

No H job was started, no main reference changed, and no original source or result was overwritten.
