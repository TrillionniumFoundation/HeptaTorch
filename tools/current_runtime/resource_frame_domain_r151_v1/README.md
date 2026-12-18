# Complete original resource frame domain

`frame_binding.py` adds a separate observer around the original resource
transport. It preserves the original request, response, resource-limit,
numeric and Owner assertions. Every original exchange is bound to its full
request bytes, response bytes, pre-frame Owner and post-frame Owner. Both
Owner snapshots pass the complete original decoder/verifier and the added
actual-source Owner domain reader. Saved bytes are lossless and independently
replayed against the original transport files and EOF ledger.

The source route remains explicitly conditional. Its existing
`all_declared_guards_and_delegations_verified` field remains false. Before
any child can launch, the separate `family_source.py` module must prove the
full initial/clone/resize and frame-interior family conditions. The observer
also checks every full64 opcode, the full64 family word, malformed-envelope
rollback and whole Owner continuity between frames.

The frame-interior static proof is still open. Whole pre/post snapshots alone
do not prove that no intermediate write changed the family word. This package
therefore does not ship a stub returning success, does not admit a missing
source proof, and does not claim runtime observations or original35 passage.
It is an isolated addition and is not a default runtime promotion.

`source_derivation.py` appends recorded whole-file inverse stages to the
resource adapter, independent resource qualifier and final original35
coordinator. All seven original cases, three suites and every original
numeric, refusal, allocation and Owner check remain present. The final two
readers require and independently reconstruct the complete observed frame
proof and exact case/frame counts. The complete three-consumer inverse has
been checked against the actual a38 original33 overlay; the derivation report
is in `reports/resource_frame_domain_r151_v1/source-derivation.json`.
