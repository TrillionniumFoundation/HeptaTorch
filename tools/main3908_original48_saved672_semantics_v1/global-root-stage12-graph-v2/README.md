# Global stage 12: bounded Root capture

This is a SOURCE-only caller for exactly stage 12 of the unchanged Global1071 segmented recovery. It has not read original 819, any other original payload, any job log or archive, and has not created an actual GO or START. Root must make a separate explicit new-scope decision before execution.

## Fixed semantic boundary

The original recovery profile is 7942a52d1005f213bb2a96179b45989095650c55 and the original loader is 2f2eb5ae69f6835ae47c2d9e442bf3ce97b134c4. Controller f10f11f555e4f9fb138ce269f1d011120d58e00e, engine 67949b5a5802a439b099f8e5718a51d953a40404, state 58240fb6e3f72bed863429ff409eebc850058572, and their fixed readers are unchanged.

Stage 12 begins at logical original read 82 and ends at 94. It reads exactly the original files 815 through 826, including two 13,179,663-byte private snapshots and the separately authorized original 819. No original case is rerun. The original reader still verifies every complete saved-file identity, part identity, original ordinal, whole EOF, Owner/source relationship, and semantic condition. The 16 MiB ordinary document/result/state caps, 675,000-byte original parts, 900,000-byte saved Base64 parts, 48 state fields, and two-private-snapshot bound of 26,359,326 bytes are unchanged.

The predecessor is the actual completed stage 11 terminal 9d5394efa0d25ce11f9e9fb08245d4058aed88ce, published with the Global7–11 records at fdb16788ea96bb729a83307362473689630ed95d. The original recovery source publication remains 8d9486cfb21edd6d8b4e7666db134d591ce4ebac. Old failures and interrupted UNKNOWN scopes are retained. The new caller cannot clear or restart them.

## Complete capture and memory

The caller reuses the exact published paged capture f4052da9c30ab032f11ed01bcba6f736aa319ff8, from ceb0e9ff5914be38a0b99a1871f1ff6e4d4f1d1e. It does not create or hash a monolithic capture JSON larger than the original 32 MiB Git-object cap.

Each original tool request and return/throw is recorded before delivery to the unchanged controller, using the exact descriptor-only journal e701f520a583df6e67576fbc654cf6b31b95c6da. The journal is append-only; successful state callbacks retain the current value per key, rather than a new copy of cumulative state history after every write. Full state callback failures retain the value and the original exception separately. The primary return/throw is retained locally before any encoding or external state callback. The same prepared controller is retained, and its original return, original throw, and complete snapshot are separately captured, even if delivery subsequently fails.

A finite number of complete journal snapshots is encoded by bounded Graph v2. Every graph object is at most 675,000 ASCII bytes. Full bytes, numeric bits, unsafe-integer marker strings, Error descriptors/cause, shared references and cycles are preserved. Custom accessors and unsupported objects such as Date remain refusal cases; their original values remain local, and partial capture cannot be published as complete. A pending SDK operation remains explicitly UNKNOWN; it is not turned into a complete return.

The source does not measure JavaScript heap overhead. It preserves the published capture limits and the original semantic reader budgets.

## Root invocation

Load and verify profile.json, load.js and bind.js by their complete pins. Use the original source callback for complete SOURCE text. A verified SOURCE cache is allowed, but the callback must not label cache reuse as a new remote API read. The loader verifies every supplied raw source body.

The pending-input.json is disabled. Only after source publication and a separate Root authorization, call:

    bindMain3908GlobalStage12GraphInput(template, {
      authorization: "ROOT_REVIEWED_GLOBAL_STAGE12_BOUNDED_GRAPH_V2",
      explicit_new_scope_819_authorized: true,
      execution_id: "global12-graph-<new-unique-scope>",
      caller_source_publication: "<actual-40-character-source-commit>"
    })

Keep the returned caller object in the same cell:

    const caller = await prepareMain3908GlobalStage12GraphCaller(
      profilePin, boundInput, readSourceRaw, actualTools, rootState
    );

This performs only the original SOURCE preparation. It does not invoke the actual stage. caller.expectedGO() returns the complete new Root authorization object. Its complete_original_expected_GO is the exact unchanged original stage authorization. Root must freeze both documents and completely read them back before execution.

For exact authorization text, use the unchanged state's stringify method:

    const SP = createMain3908GlobalRecoveryState(
      U, P, UTF8, raw => Git.gitBlob(U.utf8(raw))
    );
    const go = caller.expectedGO();
    const originalGoRaw = SP.stringify(go.complete_original_expected_GO);
    const rootGraphGoRaw = SP.stringify(go);

The identity of originalGoRaw must exactly equal go.complete_original_GO. The new caller reads rootGraphGoRaw by its complete pin, verifies all fields, and creates a fresh readback-verified Root START. The original controller then creates its own unchanged START. A preexisting Root START is a refusal. The call is exactly once:

    const outcome = await caller.runStageOnce(rootGraphGoPin);

No next stage is started automatically. A return from runStageOnce is an observation of the original return/throw, not a numerical or global PASS. Check return_present, throw_present, all secondary errors, pending SDK intents and the original controller terminal. If any unexpected throw escapes, retain caller and immediately call caller.getLastInvocationCapture(); never recreate the caller or rerun the stage.

## Two explicit publication barriers

After a complete capture exists, Root calls:

    const first = await caller.publishCaptureOnce({
      parent: exactCurrentHead,
      parent_tree: exactCurrentTree,
      message: "Publish complete new Global stage12 capture"
    });

This persists every graph object with complete remote readback, reconstructs the graph, and invokes the unchanged bounded publisher bd99b1b38c8b248e9603256def81f1db52a5b2e9. Its exact expected-head, nonforce CAS and complete before/after tree checks remain in force. The caller supplies the publisher's identityCode from the pinned identity source; it does not depend on an ambient runtime key.

The complete original publication proof and its tool records are then captured. The primary values are still retained. Root explicitly publishes this postproof:

    const second = await caller.publishPostProofOnce({
      parent: first.complete_publication.commit,
      parent_tree: first.complete_publication.tree,
      message: "Publish complete Global stage12 first-publication proof"
    });

Only after both barriers have complete original publisher proofs may Root call:

    const release = caller.confirmCommittedCapture();

No external state or original guard is deleted. No publication is retried automatically. An unknown CREATE follows the unchanged durable IO rule: at most its one read-only expected-SHA probe, then stop. The complete primary, snapshot, tool records and failure are retained if either publication stops.

As with any finite publication protocol, the second publisher's return is subsequent evidence. second.complete_final_Root_tail and release.complete_final_Root_tail identify its complete bounded local graph. They explicitly do not claim that this final tail is remotely published. Root must freeze and publish that tail and the resulting final statement before proceeding to another Global stage. Use caller.graphInterface().closure(root), persist and complete original publisher proof for that exact root; do not serialize the whole caller or local object. This does not rerun the original stage.

## Data-only extraction

caller.getLastInvocationCapture() intentionally contains retained_original_controller, capture_instance, and original_typed_journal interfaces. Do not JSON.stringify or C.pack that entire object. Its complete_capture and complete_final_capture are authoritative bounded root objects. Their full dependencies are obtained through the unchanged graph interface. All original raw values remain available locally before confirmation; supported complete values are reconstructible from the published graph afterwards.

## SOURCE controls and limits of evidence

The control program calls the actual new caller, original IO, original bounded publisher, descriptor-only journal and Graph v2 with explicitly NON_NATIVE fake Git and stage operations. It never calls the original loader, Plan, engine, original 819, payload decoder, actual Git tools or refs. It covers the exact two publication barriers, early release, repeated scope, wrong expected head, unknown CREATE, primitive throws, real Error and TypeError/cause/nonenumerable fields, custom getter refusal without reads, renderer/state failures, Date refusal, and a complete logical synthetic value exceeding 32 MiB.

The unit fixture profile is explicitly a NON_NATIVE fixture derived during source development, not a live publication receipt. The final loader and final production profile are bound separately by the SOURCE reviewer. The first control failure exposed the publisher identityCode dependency; its complete thrown TypeError and the exact five-edit fix are preserved. Initial per-tool graph draft, the journal correction, and all subsequent complete before/after edits remain evidence. No SOURCE test qualifies the original numerical stage or promotes Global HOLD.
