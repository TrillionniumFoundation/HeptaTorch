# Native MulBackward0 identities and ABI controls

This increment adds native Node type 5, MulBackward0, to the existing fourteen-module Python client. The source change is three insertions: the immutable Node subclass, the type mapping, and validation requiring native kind 3, provenance 3 and effective epoch equal to birth. Every existing type 1–4 rule and the complete original Tensor source are recovered by the inverse in SOURCE-CLOSURE.json. The other thirteen modules retain their exact bytes.

## Actual execution

The fixed V31 v3 image is 15,089,664 bytes, SHA256 f851e01d1508bf37bb8e8de5ee52bc491103c9e39a85a6b14f75af9e1d088c61. Eight new-client cases accept real native Mul nodes, and eight old-client cases explicitly reject the new type. The cases cover F32 rank 2 and F64 ranks 2, 5 and 64, each with self and distinct operands.

All sixteen sessions pass ownership audits, parent release, handle revocation, stream closure and complete replay of 880 frames. The new client also passes 152 local decoder mutation controls covering length, ABI version, node identity, kind, provenance, epoch, unknown types and conflicting cached identities. Those local controls are counted separately from actual native cases.

The initial controller passed 12/16: its class-4 cache-conflict fixture attempted high-rank clone, which returned native status 7. That original controller, its four failures and all raw frames remain preserved. The independent r2 fixture constructs a rank-2 clone solely for the existing class-4 cache-conflict checks; every actual Mul case and assertion is retained. ABI_FIXTURE_BINDING.json gives the complete forward and reverse source changes. High-rank F64 clone remains an implementation gap.

## Restore and execute the public package

The evidence index is artifacts/current_runtime/public_grad_fn_r43_v1/mul5-abi16/INDEX.json at the repository root. Its two volumes contain 2,128 complete files and 203,690,570 payload bytes: both clients, all ABI observations, V30 source basis, V31 v3 source and producer, compiler/linker, all 137 cold products, and the original V31 mixed16, value/edge32, Node20 and independent owning-root4 records.

Run the single public entry with absolute paths and a fresh output directory:

    python3 -I -S -B tools/current_runtime/public_grad_fn_r43_v1/mul5/qualify_archive.py \
      --index /absolute/repository/artifacts/current_runtime/public_grad_fn_r43_v1/mul5-abi16/INDEX.json \
      --output /absolute/new-qualification

The entry reconstructs and verifies every archived byte and mode, applies and reverses all 47 source/tool files, executes the same sixteen actual ABI cases from restored inputs, and compares every fresh wire frame with the original complete record. ROOT executed this entry successfully; public-qualification.json records the result. This repetition establishes the public reconstruction path and does not add new distinct numerical cases.

The complete native source transformation and its preserved limits are described in ../../rankn_mul_mixed_grad_r43_v3/README.md.

## Remaining integration work

The V31 v3 evidence preserves mixed16 at 16/16, value/edge32 at 24/32, original Node20 at 16/20 with 19/20 lifecycle results, and independent owning-root4 at 2/4 with 3/4 lifecycle results. Retained-gradient hooks after lazy rebase, complete Node version semantics and high-rank F64 clone continue in separate candidates. Full original source/group admission and default-runtime promotion remain open.
