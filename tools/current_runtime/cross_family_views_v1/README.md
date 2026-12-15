# Canonical views with explicit 217/220 provenance

This independent successor adds opt-in opcode `2300` and Owner family `223` over the exact qualified 2191 source. It keeps the original 217 and 220 session rules and their complete original native bodies. The present receipt is source composition and typed-SSA admission only; native compilation and numerical/lifetime qualification are separate.

## Bounded native contract

The new scope is Half and BFloat16, ranks 5 through 64, 2 through 262,144 elements, exact canonical positive contiguous strides including singleton axes, and view-chain depth 1 through 8. The ultimate leaf has zero storage offset and exactly two bytes of storage per element. Backward requires `retain_graph=True`; the original whole-chain current-Version, seed shape, dtype, independent Storage/Version and readable-seed checks remain active.

A view may have a parent from either constructor family. The 217 constructor is derived from the complete original `tad218_create_view`: its shared alias preflight uses the complete existing `tb221_alias_from_wire`, its boundary checks use the common current-chain contract, and it attaches an owned provenance Hold before validating the new node. The 220 constructor retains the complete `tb221_create` body. Both preserve actual parent edges and the ultimate-leaf ViewInfo.

Each graph-owned 64-byte Hold has eight words: magic, schema, self node, self incarnation, actual parent, parent incarnation, depth, and ultimate leaf. The 220 path preserves magic `0x4849414348323231`; the 217 path explicitly writes `0x4849414358323137`. Schema is 1. A malformed tag cannot enter through a permissive fallback. All existing incarnation ordering, parent liveness, shared Storage/Version and interval containment checks remain in the complete original chain validator.

The mixed scope uses one native IEEE gradient binding/accumulation implementation and one ordered graph destructor. The complete original `tb221_backward`, `tb_ieee_accumulation_pass`, first-gradient Version bump, two-phase reference updates, clear/get helpers, `finish_command`, `graph_collect_since` and ordered destructor stay byte-identical. The common leaf/gradient intersection is checked at stable command boundaries. It is not inserted between the updates of node references and gradient references, or while GC queue fields are transiently populated.

## Wire operations

Records retain the original 64-byte envelope and request-version field 1. Responses identify opcode 2300.

| Suboperation | Meaning |
|---|---|
| 1 | Backward from a tagged view with explicit seed and retain-graph flag 1 |
| 2 | Publish the bound leaf gradient |
| 3 | Clear the leaf gradient binding |
| 4 / 5 / 6 | Query, read, or release a public gradient |
| 7 | Construct a view through the complete 220 constructor |
| 8 / 9 / 10 | Query, read, or release a leaf/view |
| 11 | Construct a view through the adapted complete 217 constructor |

The new frame family is selected only by explicit opcode 2300. Legacy 217/218 and 220/221 commands remain subject to their previous family compatibility rule. The new scope does not admit the 217 multi-parent Add or scratch/retained-gradient engines. It does not claim general interoperability of every legacy graph.

## Actual source admission

H process `1a279b30542-10ced-1d69d` succeeded with exit 0 and complete stdout/stderr EOF. The complete source has 2,228 functions and 6,890,340 bytes, SHA256 `95f1ae2ddd27d766589afc13cad2db175c8019d18f8109f97fdc60bf245ce8bb`. Twenty shared entry/validation functions have complete original aliases; the other 2,171 original bodies are unchanged. The full inverse reconstructs every byte of the original 6,837,493-byte source `e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d`.

All new and modified functions passed complete block-local SSA, exact call signatures, branch argument types and native dependency checks. The entire 331,563-byte admission report is retained in `reports/cross_family_views_v1/source-composition-20261215`.

The first actual cold build uses the existing input32 linker with its unchanged 8 MiB application bound. Its independent invocation is retained. If that tool refuses the larger application, the refusal remains evidence and a separately pinned image16 tool must be bound explicitly. No image capacity or stack limit is silently changed.

## Remaining qualification

Actual native execution must still establish mixed-parent and shared-leaf gradients, repeated accumulation, Version refresh refusal, full late-command rollback, public gradient survival after leaf release, private intermediate retention, and final Owner-table reclamation. All native failures and complete raw streams must be retained. The old source body's identity alone does not transfer an earlier image's runtime PASS.
