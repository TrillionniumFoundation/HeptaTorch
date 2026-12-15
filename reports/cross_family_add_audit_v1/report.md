# Add and cross-family views: read-only lifecycle audit

Subject: frozen commit da191c69699db2c4160474cdc623c57910b630bf, complete 2230-function HIA aggregate, 6,896,057 bytes, SHA256 ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd. The extractor checked the complete source SHA before selecting whole function bodies. This report is static analysis. It executes no native matrix and does not qualify a new Add successor.

## Existing Add is a bounded two-chain operation

The one-edge typed_autograd217_backward accepts one op44 view and one leaf. The two-parent route is tad218_create_add -> tad218_add_leaf -> tad218_backward. It is not a generic multi-parent reverse-topological engine.

Both Add inputs must already be op44 views with valid, current chains and finite values. Their chain_leaf handles must be equal. The output has independent storage and version, equal shape/dtype, op1, parent handles at +48/+56, enabled edges at +72/+80, and each parent UID(+320) lower than the output UID. The old Add validator explicitly requires +272=0, plus no leaf gradient binding at +384/+392. Deleting the same-leaf check cannot implement two-leaf support: the rest of the algorithm assumes one common leaf.

For a shared leaf the existing backward makes two seed copies, propagates each branch to its common ancestor, merges there, traverses the common tail once, and commits once to the leaf. It bounds each propagation at eight edges and the common-ancestor search at sixteen steps. Two complete tb221_backward calls change the existing contribution accumulation and version behavior. A successor must preserve this declared behavior or establish its new behavior against fresh reference observations.

## First-gradient version is part of the contract

For a nonempty fan-in whose common ancestor is the leaf and whose leaf edges differ, tad218_gradient_policy returns policy1. The original backward does not bump the new contribution before first binding in that case. For a nonempty shared view tail it returns policy3, copies the leaf strides, and bumps once. Empty paths use separate policy2/policy4 rules.

The current tb221_backward first-gradient path always copies leaf strides and bumps once. Its commit tail is not an unconditional replacement for every Add first-gradient case. Fresh reference cases must distinguish direct fan-in, a shared view tail, duplicate branch handles, and distinct leaves, including initial gradient version and repeated accumulation.

## Temporary and published gradient roles

The old Add seed copies and edge outputs use descriptor +200=2. Before stable leaf accumulation, the final contribution is changed to +200=1. typed_autograd217_accumulate requires an unbound contribution (+400=0) with +200=1. On first binding it retains the actual gradient UID, clears +200 to zero, and installs leaf +384/+392/+360. On later accumulation it updates the existing gradient and bumps that gradient once.

The current family223 gradient_reference_retain/release gateways call the complete ua2071/TB220 role path. A retain increments the node reference and +400; release decrements +400 before node_release. Stable typed217 validation requires +208==+400<=1, scratch +416=0, valid UID/version, and its original GC-link constraints at +424/+432. The stable cross-family gradient contract additionally checks the complete TB220 validator and dedicated gradient geometry/storage validator. The latter must keep gradient requires-grad(+32)=0, not the leaf(+32)=1 rule.

Do not apply the stable intersection to every temporary allocation or between the two reference counter updates. Keep the actual temporary role contract, publish once per unique leaf, and validate the intersection at completed command boundaries. finish_command clears +200=2 temporaries before graph_collect_since; bypassing it can leave temporary rows or queued GC state live.

## Metadata and release routing need an Add identity

cross217220_metadata requires op44 and a complete 64-byte Hold with a recognized creator magic, node handle/UID, parent, and leaf identity. It cannot classify op1 Add. Its single-leaf +640 field cannot represent two different leaves.

A new Add route needs its own exact node identity and complete parent/UID/edge contract. A malformed nonzero Hold must not fall through to an untagged interpretation. Keep legacy view metadata and the family guard intact, and distinguish a real Add record from a leaf or view before choosing backward, validation, or destruction.

The current family223 dtype_original_graph_node_release selects ua2071_dtype_original_graph_node_release, which chooses ordered release only for recognized TB221 metadata. The ordered routine requires no external/gradient/node references, releases the tensor row while parent edges are live, walks every enabled parent edge, releases saved values and Holds, and clears the live flag. The untagged fallback releases parent edges before the tensor row. Adding an Add Hold alone does not select the correct destructor; classification and full release routing must change together.

Parent edges are obligations per edge. Two references to the same parent still have two enabled edges; gradient destination deduplication must not become parent-reference deduplication. Distinct leaves require independent gradient bindings and each exact UID retained/released through the existing gradient reference routines.

## Minimum coherent successor

1. Admit two complete current mixed view chains and classify their parent/leaf identities. Preserve shape, dtype, freshness, storage separation, depth and resource limits. Create a real op1 graph record with explicit Add provenance without rewriting its parents.
2. For a shared leaf, retain the declared common-ancestor/branch merge semantics and one final stable binding. For distinct leaves, propagate the independent branches to their own leaves and stage both contributions. No same-leaf assumption may remain in a two-leaf branch.
3. Validate every affected prior gradient, seed, version budget and chain freshness before persistent updates. Stage all contributions, commit once per unique leaf, and finalize temporaries/GC. The outer transaction must roll back the complete Owner if the second leaf allocation or publication fails.
4. Extend the exact node validator and destructor alongside backward. Preserve parent edges, Hold ownership, gradient UID bindings, freshness, and all old paths. Removing a global family guard or OR-ing two validators does not implement this identity model.
5. Execute fresh-reference and full native/raw replay cases for shared and distinct leaves, common tails, repeated backward, gradient read/clear, dropping intermediates in multiple orders, invalidated branches, aliasing seed, and late allocation failure. Retain exact first-gradient versions and every Owner/refcount/rollback predicate.

This is a minimum plan for a bounded new topology. Nested Adds, arbitrary legacy217 graphs, every dtype/layout, and complete PyTorch interoperability remain separate obligations until implemented and tested.
