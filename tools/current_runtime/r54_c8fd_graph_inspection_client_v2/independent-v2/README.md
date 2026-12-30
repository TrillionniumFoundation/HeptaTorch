# Independent current-HIA and client lifetime review, final v2

The exact candidate is 199341 bytes, SHA-256 71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d. No definite source or lifetime blocker was found in the reviewed scope. This review grants no native3043, SOURCE, or performance qualification.

## Boundary correction

The first candidate skipped synchronization for complete mode4/mode6 inspection frames without recording the previous native boundary. Current HIA alone did not justify that assumption: finish_command can enqueue from its final post-release scan, and failed commands do not follow the successful public tail-cleanup path.

The final candidate defaults to dirty. It invalidates the state before body conversion/native dispatch, records an epoch, and skips original sync only for an exact mode4/mode6 frame entered clean with no nested call and no active synchronization. Request failures and direct probes also advance the epoch. A failure counter prevents a caught nested failure during synchronization from being mistaken for clean completion. Successful direct probes deliberately remain dirty.

This removes the need to assume arbitrary failed native frames roll back all graph effects: after failure, the next successful observed call executes original full synchronization. The complete original synchronization and clear algorithms remain byte-identical. Query7, including actions2/3, and modes0/2/5 retain the original path.

## HIA evidence

The source package has 110 exact members and the runtime has 4470 complete functions. All function offsets, selected full bodies and dependency rows were independently bound to those bytes. The GC closure has 586 functions; view-sync has 205; their union has 588.

Complete finish_command/graph_collect_since control flow shows that post_release may enqueue an older parent after the main queue loop. Complete publicinspect_ua_entry_v1 then checks the queue and invokes graph_collect_since with floor=current state[8]. On valid Owner layout, the reviewed release closure does not allocate nodes; therefore the final scan interval is empty and successful processing drains the queue.

Complete to_view_base_node rejects a base with nonzero flags664 or view408. to_view_sync_requires only writes a view's requires_grad from stable root inputs, so a successful repeat scan is idempotent. These are successful-boundary statements, not a claim that every entry path makes no writes or all synthetic states are publicly reachable.

## Independent actual checks

Twenty local checks exercised the complete production Python classes and unchanged NativeSession wire parser under original NoEffects. They retained the first ten lifetime cases and added fresh-boundary sync, failure followed by inspection, caught reentrant failures from the event hook/body conversion/expected-opcode iterator, direct-probe failure and success, request-preflight failure, sync failure, and failure caught during real Python finalization. Transport _write/_read and backend liveness are explicitly synthetic; no native process ran.

Nine earlier local HIA checks interpreted complete pinned functions with recorded release/geometry cuts. Sixteen executed function bodies are preserved. The checks cover queue draining, post-release counterexample, public-tail second drain, failure handling, and view-sync idempotence/refusals. They do not execute the whole HIA closure or prove valid-public-request reachability of synthetic states.

All four original-to-v2 edits and three v1-to-v2 edits were independently replayed both ways with every complete intermediate hash checked. The frozen verifier also binds the final 20-case actual result to those bytes.

Two fixture failures remain: the inherited one-probe expectation was corrected to require both exact reentrant sync passes, and one internal direct-probe fixture was corrected to hold the production owner gate. Complete inverses and original failure receipts are preserved. The reviewer did not modify production candidate bytes.

## Delivery

FINAL_REVIEW.json supplies all exact identities and limits. VERIFY_PATCH.js plus BYTE_TOOLS.js replay full source transformations and bind the 20-case result. The predecessor ledger contains full 110-file binding, HIA source excerpts, nine HIA control-flow checks and precise limitations. No H job or main mutation occurred.
