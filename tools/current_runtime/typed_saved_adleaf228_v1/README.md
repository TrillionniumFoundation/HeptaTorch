# SavedOriginal requires-grad Float32 leaf draft: wire 228

This independent candidate extends the exact 2,115-function SavedOriginal220 parent. It preserves the parent numerical, gradient, graph, detached219, original220, and public Tensor functions. Four entry/audit bodies delegate to the old bodies and add one distinct Saved record format. The current candidate has 2,136 functions, including 21 new bodies. It is not a claim of complete SavedVariable or autograd compatibility.

## First declared domain

The input is a normal Float32 leaf, not a view, with inline rank 0–4 geometry and at most 262,144 elements. It must require gradients at save time. The original node and its UID, the actual gradient binding at descriptor offsets 384/392, and the current requires_grad flag are retained. Later changes to requires_grad or the gradient binding are observed on that same node. Hooks, non-leaf restoration, forward AD, high-rank typed geometry and other dtypes remain outside this new entry.

The pinned SavedVariable implementation takes its `saved_original` path for a no-hooks leaf and returns the held original Tensor after checking the saved Version. It does not create a replacement autograd object in that path. This HIA implementation therefore retains the real native leaf identity and its existing gradient functions; it does not introduce an unconnected accumulator token. Public numeric handles are local transport generations: a surviving public reference is acquired again, while a Saved-only original is republished under a new handle generation with the same descriptor node and UID. No Python object address is represented or compared across runtimes.

## Ownership and stale Version

The 192-byte private Hold has a distinct magic and wire 228. One private Tensor reference increments descriptor 312 and total 208. The original graph audit still requires total208 = graph376 + private312 + gradient400 + children600. The optimizer audit first counts its original owners and original220 records, then the new records, and retains its exact 336 == 312 check and reset. The Saved row borrows Storage and Version through the retained Tensor; it does not count them a second time. The structural snapshot deliberately excludes Version equality, so a stale record can still be released. Check and unpack use the original graph_saved_check before returning an original.

No existing graph collection or numerical body is changed. Releasing the final Saved decrements its private reference and invokes the existing collection at the public command boundary. That original collection releases the retained Tensor and its actual gradient owner when their final references disappear. Mutation, allocation and publication remain inside the original whole-Owner transaction machinery.

## Source and execution evidence

The complete parent is 6,683,011 bytes, SHA-256 fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa. The composer checks the entire parent, all 2,111 unchanged function bodies, all four exact declaration/effect lines, the old delegated release and command bodies, the whole reverse transformation, and the unchanged external call set. The original typed SSA checker accepts the 25 new/replaced bodies with a maximum of nine block parameters, under the unchanged limit of sixteen.

The complete original Python parser and partitioner have also run on this exact candidate and produced 39 units. Their original output is kept separately; the generated source report deliberately retains its creation-time null actual execution fields. No cold compilation, native Saved lifecycle, or official requires-grad reference has yet been completed for this candidate.

## Opcode correction and current-main evidence

The immutable wire227 draft conflicts with the subsequently published main unfold227 route. This independent successor changes only the new namespace, wire and Hold magic; the original2115 and all Saved semantics remain unchanged. The old draft, its failed overbroad literal check and prior original SDKs are retained.

The complete command/family routing census binds current main d6c2eb25df7d05956ed127cee01b6a3c83f56da2, full fixed2019 and fixed2077 sources, and the actual current-main source constructors. It reconstructs 217 command bodies and three family/entry bodies. The outer route selects unfold227; no route selects228. Complete2115 has one non-command literal228 in exha_amd_seed_group_3, unchanged. The new Hold magic is absent. This is source-only routing reconstruction, not an execution or compilation of main2191 or a future main reservation.

## Next independent validation

The lifecycle plan keeps exact owner, gradient, Version, identity and rollback checks. It includes save before and after real backward, repeated unpack, an already-retained gradient, clearing and rebuilding a gradient, releasing every public original while Saved remains, both release orders, stale Version after a no-grad mutation, and input-domain rejections. The new candidate must be freshly compiled and run. Official reference must use raw SavedVariable unpack, not the detached219 wrapper; it must retain raw intra-run identity and full state observations. Old noAD16/detached36 results do not qualify this domain.
