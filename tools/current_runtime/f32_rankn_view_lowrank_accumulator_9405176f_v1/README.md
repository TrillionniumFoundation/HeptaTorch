# F32 high-rank view backward: low-rank leaf accumulator

This candidate is derived from frozen D29 and changes exactly two private functions in layernorm_interface_r46_v1. Shared validators, numerical scatter, seed conversion, leaf-binding providers, the other 4,724 complete function bodies, client, and original 14 caps remain unchanged.

## Actual results

The original 4a70 public view12 had 0/12 PASS: both F32 controls failed at their first backward with status 9 and ten F64 seeds failed with status 2. D29 had 0/12 PASS: all first backward requests failed with status 9. All 12 initial comparisons had zero differences.

Root's exact first-133-frame capture preserved both complete Owners. Their equality was observed, not required. The original module-scoped 7,092-byte source VM reproduced status 9 at retainedlayout_accumulate after computing contribution node 9.

The new complete113/original64 source gate passed: 4,726 functions, 45,800 blocks, 217,564 operations, 27,961 imported call occurrences; CPU 1.549273 seconds, wall 1.615018 seconds, within original 10/15-second and 256 MiB limits.

The candidate command on the exact lawful Owner passed through the unchanged original VM: return 1, status 0, no terror, 3,986,996 steps; CPU 3.974441 seconds, wall 4.024065 seconds. This is one isolated command result.

## Change and complete inverse

seed64_f32_view_backward_v1 retains clean-status, explicit-seed, retain, F32/rank5..64/kind44 gates. Its F32 seed branch calls existing sum32_rankn_view_backward_v3. seed64_f32_view_checked_v1 changes only its accumulator callee to existing sum32_rankn_view_accumulate_v3, retaining the original high-rank route and private fully checked low-rank F32 leaf route.

PATCH.json has both complete old/new bodies and four existing providers. COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json has complete old/new units, aggregate literal edits, complete manifest/profile/ENTRY inverses and 109 unchanged package members. It reconstructs the candidate from exact D29.

Place the assembler, constructor, PATCH, original typed checker and original VM together under controls, and the exact assembly relation under assembly-v1. Invoke CONSTRUCT_COMPLETE113.v1.py with the exact D29 --package/--entry and a fresh --output. It runs original parent and candidate ENTRY load/check/recheck.

Root owns new native compilation, MACHINE and public view12. Their qualification is not inherited from D29 or this source/VM result. Full case streams, Owner gzip and complete source-VM traces are transported separately. Original FAIL and UNKNOWN identities remain unchanged.
