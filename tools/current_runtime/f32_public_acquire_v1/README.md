# Explicit public ownership for F32 version2

This source layer changes one complete function in the final 2440-function image. It adds `[221, 2, 12, handle, 0, 0, 0, 0]`, which acquires one additional public reference to an already-public F32 Tensor of rank 2–4 and returns its resolved Tensor handle. It reuses the complete original `native_softmin_protocol_public_acquire` implementation, including its encoded counter and overflow guard. The source count remains 2440: there are no added functions.

## Actual failure that motivated the change

The original standalone720 v3 run [49696808928](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49696808928) failed at the exact `public_count == 3` predicate. The separate capacity720 v3 run49696809042 failed at the same predicate. Both original failures and their complete official logs remain retained.

The read-only original-artifact diagnostic [49704851847](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49704851847) checked all bytes of the original ZIP, TAR, member contents and links. In the first case, frame11 contained three successful getter calls:91,217/version2/action2,221/version2/action2. All returned gradient handle8606711813 for target4311744513. The retained699024-byte Owner contained gradient descriptor5 with public word25, byte offset200, equal to1. The original exact-three predicate therefore remained false. No native comparison was relabelled as passing.

The actual compiled getter, publication, counter and acquire functions match their complete frozen predecessors. Publication preserves an existing public word. Repeating these getters provides the same handle; it does not establish three independent owned references. The actual image also contains the older owning typed217/version1 getter, but these version2 commands do not call it.

## Exact route through the final typed image

The final `command` handles60011/version2 and typed217/version3 or221/version3. Version2/action12 proceeds to the complete `tt60011_previous_command` fallback. That function is the whole original F32 dispatcher under an explicit name. Its public F32 rank2–4 selector enters `f32_public_ad_v2_command`.

The patch admits action12 only for opcode221/version2. All other operand words must be zero. The new branch calls the original acquire helper with amount1, then uses the unchanged original finish and response path. The entire typed outer dispatcher and whole F32 fallback are fixed by complete-body identities. The patch leaves the legacy91 getter, both version2 getters, all typed version1/version3 getters, actions1–10 and the original action11 refusal unchanged. Opcode217/version2/action12 remains refused.

The existing acquire helper changes the public-reference word, without replacing the Tensor, Storage, Version, gradient binding or graph. All existing numerical, VJP, view, lifetime, allocator and release functions remain byte-identical. Every original request still uses the existing complete Owner transaction.

## Source admission

`changes.hepta` contains the one complete replacement. `source-edits.json` records the two literal source edits and restores every byte of the original14467-byte function. The new body is15637 bytes. The complete original getter/clear/view/drop/query/finish/error suffix is unchanged.

`patch.py --check-sources` checks all four package files, all pinned producers, the full function inverse, SSA, the whole typed dispatcher/fallback and the recorded actual failure. This is a source check; it does not construct or execute the complete image.

`patch.apply(parent_bytes, whole_parent_identity)` requires all2440 complete ordered predecessor functions, the complete fixed predecessor function, all public policy identities and both actual dispatcher bodies. It changes only `f32_public_ad_v2_command`, restores the entire original aggregate by inverse, checks all2440 functions and calls, and records all2439 unchanged bodies. The receiving constructor must separately replay the complete pinned final2440 source and admission before calling it. Function count alone is not admission.

## Required numerical successor

The720 successor must issue explicit native acquires to establish the original three owned public references and keep the exact-three predicate and all three original release transitions. Temporary getter observations must determine existing ownership before publication and acquire/release only their own additional references. They must not release pre-existing user references.

The original720 recipes, six entry orders, both release orders,4320 committed backwards,2160 rolled-back backward requests,12960 lifetime phases,5800 original rollback frames, full physical replay and corruption control remain required. The complete original5436 same-graph matrix and every final2440 inherited population remain independent requirements on the exact new image. The old20MiB/128MiB resource bounds remain unchanged.

No original source namespace, failing comparator, image or branch ref is modified by this package. The patch and its source workflow do not grant native, numerical or resource qualification. Full PyTorch compatibility remains unqualified.
