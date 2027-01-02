# Cat/Stack variable parent edges: original failure and scoped address repair

This checkpoint preserves the complete original 99e64d3b source, fixed Torch reference, and actual native failure. It also supplies the independently prepared d690c378 source repair and its complete source/profile inverses. It does not qualify the repaired candidate's native application behavior.

## Observed results

| Identity | Result | Scope |
| --- | --- | --- |
| Torch 70380 | PASS, 16 cases / 46 stages | Fixed Torch 2.15.0+cpu reference, including ordered parent edges, repeated parent identity, absent parents, gradients, and views |
| Source 36152 | PASS | Original 99e64d3b complete 113-file / 64-unit source checks |
| Native 78890 | FAIL, 16 completed / 2 passed / 18 stages | All 14 requires-grad cases stopped when the real class 50/51 payload reported unknown arity; the two no-grad cases completed |
| Read-only 94299 | PASS | All 16 original request/response streams read; 28 actual class 50/51 responses carry UINT64_MAX arity |
| Source 64087 | PASS | Repaired d690c378 complete 113-file / original 64-unit source checks; total child CPU 8.408142 seconds and wall 9.061444 seconds |

The original native failure is not reclassified as a pass. No failed native process or Torch reference was repeated to create this checkpoint.

## Scoped source repair

The original `tensor_join` stores the result of `alloc` at descriptor offset 184. The original allocator returns a tagged logical address. The original unit-local word reader resolves it through `object_address` before accessing buffer bytes. The new 99e64d3b arity guard incorrectly compared that logical address directly with physical `buffer.len`.

The d690c378 body adds one call to the existing `object_address`. Its result is used for alignment and physical extent checks. The original logical address is retained for the original count read. The four exact edits preserve all 4,634 ABI headers, all unit declarations/imports, the other 4,633 complete functions, every existing call's order, all 14 client files, and every original resource limit. The original RReLU class 52 and non-join arity paths are unchanged.

The exact internal pointer value was not captured from the original native process. The diagnosis is a complete source-address relation joined to the observed unknown-arity payloads. This checkpoint does not claim a complete Owner-domain or first-trap proof.

## Complete custody and recovery

`capsule/INDEX.json` binds 38 exact base64 transport parts. Together they recover the whole 7,316,893-byte ZIP (SHA256 `b9e86b12d545b4f9fceb99c66b6199a04e1558cc5b673a37e24ec3eee7367069`). The ZIP has 353 members: its manifest and 352 originals totaling 42,220,614 bytes. It includes the full 99 package, all fixed-reference outputs, all 16 native I/O streams, original failed preparation versions, controllers, and complete inverses.

The capture read every member and re-read every original. A separate execution of `RESTORE.py` rebuilt all 352 files from the parts and compared their whole byte identities. It executed no recovered program. Physical identities are preserved as exact decimal strings in the raw manifest; restored files are new physical entities.

The repaired d690 package can be reproduced from the restored 99 package with the provided complete-body patch and `address-fix/PREPARE_COMPLETE113_ADDRESS.py`. Its already observed original source-gate results are supplied separately. Native65 and MACHINE results are owned by the separate build task and are not inherited by this checkpoint.

## Unchanged scope and limits

The public join scope is F32, Cat input rank 1–4 or Stack input rank 0–3, with output rank 1–4 and the existing packet-size bound. The fixed reference covers 1–17 parent occurrences, mixed requires-grad flags, repeated parents, empty tensors, no-grad, transpose/slice views, and gapped/broadcast leaves. It is finite evidence, not a claim over every supported count or every dtype/rank.

Application limits remain 90 CPU seconds, 120 worker seconds, 150 outer seconds, 2 GiB address space, nice 19, and unchanged cleanup/EOF requirements. Source construction retains 10 CPU / 15 worker / 20 outer seconds and 256 MiB. The original 14 native limits are unchanged. No damaged Owner, malformed wire, source VM, or additional Torch experiment was run for this repair.
