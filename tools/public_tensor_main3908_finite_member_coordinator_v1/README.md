# Explicit finite Tensor188 coordinator — SOURCE only

This package adds an outer coordinator for one explicitly enumerated, contiguous member list within 3..187. The default request contains exactly 185 ordinals, 3 through 187. It preserves the published single-member driver and each member's original A/B operation, capture, checkpoint and publication proof. It creates no actual member, GO, START or ref during SOURCE preparation or the included NON_NATIVE controls.

The single-member driver remains the unchanged published source from commit 7842f6d47fdead0dc8f6e68013882df32895a703. This new coordinator has a finite outer loop; the original single-member driver still has no member loop. A new finite authorization must bind the full ordered list and its first committed checkpoint. The original single-member authorization does not authorize this sequence.

## Fixed source entry

The callable entry is:

```javascript
prepareTensor188FiniteCoordinator(input, readWholeSource)
```

Use the complete source-input.json and source-manifest.json. The reader receives a complete pin object and a role, and must return the entire original text. The entry validates every complete SHA-256 and Git identity, rejects the eight original ZIP body pins as SOURCE reads, and constructs the unchanged original single-driver interface without running a member.

The published input fixes single_member to 7842f6d47fdead0dc8f6e68013882df32895a703 and leaves coordinator as null. A caller may supply a newly constructed SOURCE input with the same exact schema and manifest, replacing only coordinator with the actual publication commit for this package. No fabricated publication pin is supplied here. The fixed profile itself remains SOURCE-only.

SOURCE preparation reads 75 distinct immutable objects through 95 role reads. Repeated member preparation uses that fully verified fixed source cache. Its records explicitly say VERIFIED_FIXED_SOURCE_CACHE and remote_read:false; cache reuse is never represented as a new tool GET.

The returned object exposes source, default_request, template(request,parentRaw), START(goValue,goPin,GOpublication), open(request,parentRaw,environment), source_cache_audit() and openedScopes().

## Real starting parent

ordered-request.json binds the newly published member2 recovery checkpoint:

- Checkpoint a640c23363b3b6fb4e44fa459d2087c51faf0f8a, at reports/public_tensor3908_saved188_independent_batches_actual_v1/member-002/checkpoint.json.
- Complete index 5ee64772be1f9e67b54f3a750810887eb76c14e7, at the same directory's complete-index.json.
- Checkpoint publication 09139fdee07397ab172b07bc658c2d4bd6b0301a and tree 7cd33508c82f1fa5bdfb3c1eee42e2118244291c.
- Whole post-publication proof 079704684d122efcd607a445a47b13726e36b589, published by 1cd763140d5f36dac949f03eddbe5ad491054891.

The original unchanged parent validator has consumed all three complete metadata texts and verifies next_member=3. The previous member2 B invocation and the old saved188 g16:244 invocation remain UNKNOWN. The new member2 recovery's success does not change either historical status.

parentRaw is the exact three-text object {checkpoint, member_index, post_ref_proof}. Neither the caller nor the coordinator may replace it with summaries. The complete parent binding and the original raw identities are supplied with the author evidence.

## Root-only actual invocation

This describes the interface; this package has not executed it.

1. Root verifies and publishes this entire SOURCE package. Prepare with that real coordinator commit and the fixed single-member commit.
2. Root whole-reads the exact starting checkpoint, index and post-ref proof and calls prepared.template(request,parentRaw). With a missing real parent or either source publication, it returns HOLD and complete_GO:null.
3. Root publishes and verifies the exact returned complete_GO. It contains the entire list, complete starting parent, both real source publications, source manifests, unchanged original independent GO and complete plan. Root then constructs prepared.START(complete_GO.value, complete_GO.pin, actual_GO_publication), publishes it, and reads it back completely.
4. Retain one prepared object and one handle from prepared.open(request,parentRaw,{tools,state}). Root grants exclusive use of the branch during this invocation. The handle accepts one call only:

```javascript
handle.run({
  authorization: "ROOT_REVIEWED_TENSOR188_FINITE_ORDERED_COORDINATOR_V1",
  GO: completeGOPin,
  GO_publication: actualGOCommit,
  START: completeSTARTPin,
  START_publication: actualSTARTCommit,
  expected_head: actualCurrentHead,
  expected_tree: actualCurrentTree
})
```

There is no hidden scheduler, retry, resume or unlisted member. Duplicate, reordered, gapped, out-of-range and expanded lists are refused. The first ordinal must equal the fully validated checkpoint's cumulative_members, and each subsequent checkpoint must advance exactly one member.

After any returned or thrown value, retain the original primary with explicit presence flags before calling handle.captureLastInvocation(). Keep the same handle and record the exact thrown value, including null, undefined or false. If the typed renderer refuses, handle.getLastInvocationCapture() retains the original primary, current driver/writer and capture attempt. That local object includes callable interfaces and must not be blindly JSON-serialized. Use the explicit data-only capture path; preserve its original local values if that path fails.

## Required per-member order

For each ordinal, the coordinator fully binds the published parent, constructs a fresh single-use driver from verified fixed SOURCE, and calls that driver exactly once. The unchanged driver must return all five original commit barriers in this order:

1. read-start
2. phase-a-capture-and-intent
3. publication-start
4. checkpoint-and-index
5. post-publication-proof

The full original result must include successful confirmation and release, both phase capture identities, its complete driver journal and the complete returned final capture. The coordinator then reads the actual new checkpoint, index and post-ref proof, validates them with the original parent binder, and commits the entire original driver primary and data-only capture before advancing.

No FAIL, UNKNOWN, missing snapshot, missing publication, wrong confirmation or incomplete durable acknowledgment permits a later member. A failure stops this new scope, preserves the original primary and current state, and never retries either the single driver or an unknown CREATE.

## Capture storage and final tail

The completion writer uses the unchanged durable IO, bounded publisher, descriptor-only Root capture and single-member boundary. It records complete original SDK arguments, return values, throws, state values and failed capture attempts.

A complete immutable text may be replaced within the stored capture representation only after this invocation has whole-read it and verified its exact identity. The reversible representation keeps its full pin and string-vault position and checks complete byte-for-byte reconstruction. It preserves all original values; repeated successful per-event encodings are not copied again into the writer's own control capture.

Own-property data descriptors are used when considering SDK text for reuse. A custom accessor is rejected before being read. No user getter is run to obtain an identity or a success marker.

New control captures are bounded independently: whole control text at most 268435456 bytes, at most 2048 storage parts, scalar-safe fragments with an initial 262144-byte target, each JSON container at most 675000 bytes and its manifest at most 900000 bytes. Every part is completely read back, and complete offset, length, identity and EOF checks precede publication. These are capture storage bounds; none of the original ZIP, member, CRC, EOF, numerical or resource limits is enlarged.

Only the current member's complete driver and writer are retained. Completed-member records contain identities and receipts. Before a later member starts, its writer durably stores the preceding member's full control frontier. This prevents cumulative copying of every earlier member's full local state.

The final returned control frontier necessarily includes operations after the last control commit. The result explicitly sets Root_must_persist_final_control_frontier:true and final_control_frontier_remote_persistence_claimed:false. Root must capture and durably save that final frontier and the coordinator's complete return/throw before claiming the whole invocation's evidence is preserved. This package does not claim an infinite self-capturing publication chain.

## SOURCE validation and retained history

The author executed 22 explicitly NON_NATIVE cases with 287 assertions. The order/error cases use the real coordinator and protocol with a simulated driver/writer. The writer cases use the real completion writer, unchanged durable IO, boundary and bounded publisher with fake Git tools. They do not decode a real member, fetch a real payload, create an actual START or update a real ref.

Controls include success with two sequential members; null/false primary throws; unknown capture writes; missing durable acknowledgment, post-ref proof, confirmation or snapshot; empty/duplicate/gapped/reordered and below-3 lists; old authorization; expanded GO; wrong START; wrong or unpublished parent; pending SOURCE; a real-writer success; an unknown CREATE with exactly one read-only probe and no retry; and an SDK accessor refusal with zero getter calls.

The earlier interrupted g25:172 NON_NATIVE run remains UNKNOWN. Its original interruption, source manifest, controls and source construction are retained. The new V3 run is independent. Actual old g16:244 and old member2 B are also retained as UNKNOWN.

replayTensor188FiniteSource(input,readWhole,onCapture) independently reconstructs the entire SOURCE preparation and parent binding, verifies the complete forward/reverse source edits, reads all author control captures through their complete bounded parts and executes the 22 explicit NON_NATIVE cases. onCapture receives each full fresh typed capture before the next case. The deterministic projection compares every stable control field and assertion; real Error stacks are preserved in full separate captures and are not claimed byte-identical across call sites.

The final Ready identifies the exact fresh replay outcome and all whole artifacts. These are SOURCE and NON_NATIVE results only. No remaining member or Tensor numerical qualification is claimed.
