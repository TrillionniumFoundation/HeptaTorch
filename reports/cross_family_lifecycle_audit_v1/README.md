# Cross-family autograd lifecycle audit

The 217/218 versus 220/221 session restriction remains an open implementation blocker. This is a static audit of exact parent sources, with no production HIA change and no mixed-native qualification.

## Subjects and gateway population

The source index binds the entire 2019 parent (0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6), 2071 child (0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f, family220/221) and 2077 child (faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8, family217/218). Both children change nine of fifteen shared bodies. Their intersection is exactly command, tensor_row_release and u1542_rankn_adview_base_valid.

All fifteen shared functions are command; dtype_original_gradient_audit; dtype_original_graph_node_release; gradient_binding; gradient_reference_release; gradient_reference_retain; gradient_shape_matches; private_tensor; rankn_descriptor_valid; scalar_previous_dtype_audit; tensor_row_release; u1542_rankn_adview_base_valid; u1542_rankn_adview_descriptor_valid; u1542_rankn_adview_or_original_descriptor_valid; u1542_rankn_adview_public_state_valid.

The complete extraction rechecks whole source bytes, exact function counts and identities before and after. Eighteen complete diffs and thirteen inspected whole helper bodies accompany this report.

## Concrete conflicts

| State | Family220/221 | Family217/218 | Consequence |
| --- | --- | --- | --- |
| Graph-op44 descriptor+272 | tb221_metadata requires a private64-byte Hold, magic5208766201260552753/schema1, binding node/UID320/parent48/leaf640 | tad218_view_local requires +272==0 | Opcode and rank do not identify a unique ownership schema |
| Gradient +384/+392/+360 | node/UID/bound flag validated by tb220_private_gradient and tb220_shape_matches; bound-base predicate requires distinct gradient Storage216 and Version224 | typed_autograd217_binding_valid uses gradient_valid/shape_equal and UID320, gradient refs400=1, plus its scratch416/nodeRefs208/live-Version rules | Validation, retain, release and auditing must share one binding contract |
| Tagged graph release | Require200=208=0; release Tensor while parent edges live, then graph edges, Saved280/288/296, Holds248/256/264/272, live304 | Preserve local-view row when208>0; otherwise previous release, with original parent-edge-first graph destructor | Choose one object-specific destructor order and consume roots once |
| AD base validation | Exact previous base or complete tb220 bound-base extension | Base structure followed by typed_autograd217 binding verification | A blanket OR does not prove common lifecycle semantics |

The original unified gateway reads Owner control4088. Values0/217/220 are committed states, bit256 is the trial flag and bit512 is the successful claim flag. Full-frame preflight rejects an opposite-family command before execution. All fifteen gateways dispatch to parent aliases using this session value. This audit preserves the restriction.

## Minimum coherent successor

1. Audit all occupied descriptor/Owner words. Introduce immutable per-node schema/provenance in a demonstrated free field or versioned sidecar. Tagged views already have recognizable metadata; generic leaves still need explicit origin or a proved shared compatible representation.
2. Define one total live-node/UID classifier returning exactly one schema or invalid. Every shared gateway must consume the same result. Independent disjoint graphs coexisting is a smaller milestone than shared-leaf mixed-topology support.
3. Normalize each graph edge and ultimate leaf by node plus UID, enabled state, dtype/layout, Storage/Version, saved-version and owned-reference obligations. Constructors publish these atomically.
4. Unify empty/bound gradient states and get/clear/retain/release/audit, including scratch and public/retained roles. Do not validate by one schema and release by another.
5. Implement one ordered destructor per object schema. Retain parent/base evidence until dependent Tensor/ViewInfo teardown, then consume graph/Saved/Hold roots exactly once.
6. Implement mixed topological backward and a per-edge VJP contract with explicit accumulation order, dtype/IEEE behavior and whole-operation rollback. The complete numerical backward bodies have not been independently reviewed in this packet.
7. Keep both original complete matrices. Add both mixed creation orders, view/add chains, repeated parents and shared leaves, grad get/clear/rebind, stale UID/Version rejection, release permutations, retained/public roots, complete Owner rollback and actual OOM recovery. Change status7 only within an actually qualified mixed domain.

## Evidence and limits

source-index.json binds each parent and each full diff. helpers/ contains the whole inspected helpers. extraction/ preserves the exact requests, authoritative successful terminal records and complete stdout/stderr. gateway-original.hepta is the unchanged unified gateway source.

This report is not a universal behavioral-equivalence proof, a mixed-native PASS, or a PyTorch API coverage claim.
