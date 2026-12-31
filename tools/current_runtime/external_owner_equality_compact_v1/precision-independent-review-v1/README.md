# Independent review of external_owner fixed-equality reads

## Result

The complete four-edit relation, complete original 2,445-byte local getter, complete candidate function, original symbolic checker/proof and actual model summary were read. An independent typed source checker actually ran in the functions V8 isolate in 0.483 seconds and accepted the narrow relation. It did not execute the original 395-function VM model, compiler or native runtime, and it establishes no resource or qualification transfer.

The exact reviewed relation is `63e774885ce03b351dd33099f98cfd5dcc7d05eb`; the original getter is `f82267f549e8a6375806f8cda38bda1acc536227`. The only changed block is `life_owner_scan` in `native_f32_graph_external_owner_r46_v1`. The complete public signature and all other blocks are unchanged. All four edits reconstruct the candidate and reverse to the original complete function.

## Typed values and full data domain

The removed whole-word SSA values each occur exactly twice in the entire original function: their definition and their one equality use. No edge argument or later block consumes either word. The new function has 261 unique named declarations versus 203 before, with no duplicate SSA declaration found by the independent full-function inventory.

The original getter reads eight u8 values at successive addresses and zero-extends them into disjoint u64 lanes, with shifts 0, 8, 16, 24, 32, 40, 48 and 56. The independent checker verifies every shift count and that every potentially shifted-out bit is identically zero. Consequently those checked shifts cannot add a value-dependent trap for any byte input.

The new active comparison XORs byte zero with 1 and ORs all remaining byte bits. The new kind comparison XORs the first two bytes with 93 and 247 (the little-endian bytes of 63,325) and ORs all remaining bytes. Equality of each folded u8 to zero is exactly the same set of 64 input-bit constraints as equality of the original assembled word to its fixed target. The independent checker derives and compares all 128 constraints from the actual typed instruction bodies; this is not a selected-input comparison.

## Ordered reads and first failure

Each replacement preserves the same `object_address(state, logical)` call and then all eight buffer loads in order. Under the explicit original x86-64 usize=64 assumption, repeated usize `+1` is the same modular address sequence as casting each original u64 `base+i`. Both complete address-call/load event lists match, including every first-failure prefix.

The full source confirms all eight active loads precede the kind address call and all eight kind loads. Both sets finish before the original branch. A mismatching active byte does not skip the kind read. No added store, hidden call or early branch exists in the replacement sequences. All original graph-count and error paths outside the block are retained byte-for-byte.

The address helper is treated as the same opaque effectful call at the same point. This local review does not independently re-prove its complete transitive body or re-run the 395-function model. It binds and preserves its invocation, including a possible trap before any data load.

## Native and resource boundary

Inlining removes the two local getter call frames and adds local SSA values. The abstract source relation is not a native call-frame or stack-budget proof, does not establish executable size or speedup, and does not transfer a previous image's qualification. The actual new unit/object and full machine64 admission remain separate. No peer source file was modified by this review.

The original model report `238c252dad471eadddc58c1a650daacb5e0a5e87` reports 4,160 cases, 43 first traps, seven write cases and eight rejected mutants. That report was read as a report; its full case capsule was not independently re-executed or claimed newly observed here.

## Evidence

The independent checker, actual terminal, complete typed constraints, ordered event prefixes and full SSA inventory are included with all five whole input documents. All delivery blobs have complete Git readback.
