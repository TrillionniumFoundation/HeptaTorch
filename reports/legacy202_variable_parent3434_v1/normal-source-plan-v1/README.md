# Normal cat/stack variable-parent source plan for current3434

This package prepares one normal public trajectory for the variable-parent table branch of `ranknlegacy202_table_count`. It does not change HIA code and has not executed the planned trajectory.

The exact whole runtime is 11,274,792 bytes / SHA256 `28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718`. The complete source index and the preceding single-Owner source lineage are included. The 137 selected whole HIA functions total 405,878 bytes. They bind the public command formats, original join construction, full table geometry, gradient clearing, parent counting and release. This selected evidence is not presented as the runtime's complete transitive call closure.

## Public commands and original internal operations

| Operation | Public opcode | Internal descriptor operation | List payload |
| --- | ---: | ---: | --- |
| cat | 34 | 37 | three full public handles, in order a, b, a |
| stack | 35 | 38 | three full public handles, in order a, b, a |

Public opcode 37 and public opcode 38 have other meanings; this plan never uses them as join commands. Both joins use axis 0. The public list occupies 32 bytes: one u64 count and three u64 handles. The original allocator stores a separate 56-byte private table: a count and three 16-byte parent/captured-flag pairs. Its initial Version column is subsequently replaced by the original history recorder's captured requires-grad flags. These final flags are not saved Version values.

Every tensor begins at a normal public opcode 1 constructor. The plan uses the original 64-slot, 131072-byte-pool initialization and original growth policy. Handles are always bound from public responses during any future execution. The99 encoded frames in the source reviewer are encoder-only examples with syntactically valid symbolic tokens; no Owner is created or modified by those checks.

## Exact values and gradients

The two owning F32 leaves are a=[1,2] and b=[3,4], both shape[2] with requires-grad enabled by the original constructor. Both roots remain alive together.

| Root | Output shape | Flat output | Explicit upstream seed | Expected a.grad | Expected b.grad |
| --- | --- | --- | --- | --- | --- |
| cat([a,b,a],0) | [6] | [1,2,3,4,1,2] | [1,2,3,4,5,6] | [6,8] | [3,4] |
| stack([a,b,a],0) | [3,2] | [1,2,3,4,1,2] | [2,-1,3,0,-2,5] | [0,4] | [3,0] |

The first root receives ordinary opcode 57 with explicit seed and retain 0. Public 91 publishes its two leaf gradients. Public 92 then clears both leaf bindings while those gradient objects remain publicly held. Only after those clears does the stack root receive its own ordinary 57. Its expected gradient is therefore the second row, not the sum of the two rows. The second pair is also published and then unbound with public 92.

The independent mathematical reviewer uses BigInt linear Jacobians and exact differences. It checks 12 forward coordinates, 16 individual directional differences at two step sizes, two full simultaneous directions, all relevant F32 bit patterns, and the reset ordering. The report has 88 checks. A separate exact dyadic reviewer reproduces the complete original 256-occurrence cat and repeated scalar stack fixture response bytes. That is mathematical verification of fixed preexisting fixture data, not execution of current3434 or Torch.

The fixed PyTorch FunctionsManual.cpp and derivatives.yaml source at commit 1e01386daf1889e5085e557c070fb5afd93f8da2 provides the original per-occurrence narrow/select derivatives; its license is included. No installed Torch version was executed or qualified.

## Required normal lifecycle evidence

The complete plan has 99 public commands, 32 query/read pairs, nine original Owner 53 audits, two ordinary 57 calls, ten public acquisitions and ten matching releases. All queries, reads and audits must preserve the entire committed Owner byte-for-byte.

The two tables create four captured parent occurrences of a and two of b. Releasing the cat root must change these original 88/208 counters to 2/1; releasing stack must change them to 0/0. Both private table Hold and Storage generations must retire on their corresponding root release. The original complete release functions and source identities are included.

The original normal92 path clears 360/384/392 and releases one private binding reference. It does not consume the gradient's already acquired public reference. All four held gradient objects must retain their complete values, Storage and Version through the binding clears, both root releases and then both leaf releases. The plan finally drops those four gradients and both seeds and applies the original empty-Owner predicate.

Cat/stack do not use matmul's ordinary Saved 280/288/296 lifecycle for this fixture. Their parent tables remain graph-owned through backward and are released when the corresponding graph node is destroyed. The plan does not import a matmul freed-marker 328 requirement or a second-backward error 7/10 requirement.

## Coverage still to obtain

The eventual execution must establish each operation 37 and 38 table separately from its descriptor, full table bytes, live Hold/Storage, parent handles and captured flags. Aggregate function coverage alone is insufficient. It must also record the table_count/table_ready branches, both empty and active leaf-binding branches, and the complete legacy202 audit/restore path.

Use an observer for the complete original inline descriptor family. The existing matmul-only capture's operation 25 and zero-history assumptions must not be applied to these join roots. The current package is a source plan, exact mathematics and normal-frame encoder check; the 99-frame HIA trajectory, native and Torch execution are pending. All original resource limits remain unchanged.
