# F64 native capacity increment (R40)

This package preserves the published audit8 runtime byte for byte and changes only its compiler module placement. All 3,941 whole function bodies and signatures remain unchanged. It creates 42 native units, reducing both the qualified source and ELF external-call census from 32,759 to 32,712. The fixed 32,768-call capacity therefore has 56 remaining slots, a net gain of 47. All 14 compiler/linker/stack limits remain unchanged.

The existing 32-case suite still has 20 semantic passes and the same 12 semantic failures; all 32 lifecycle contracts pass. The separate eight-case audit suite passes 8/8. All 40 complete case observations and 160 old/new native/replay request/response stream pairs are byte equal. This increment adds compilation capacity. The default runtime, original35/source33 gates, and the 17 overall rewrite gates are unchanged.

## Reproduce the complete source and cold build

From the repository root, use an absent absolute output directory and the pinned Linux x86-64 native compiler/linker. Python must be unoptimized and use -I -S -B.

```sh
python3 -I -S -B tools/current_runtime/f64_numeric_capacity_r40_v1/run.py \
  --repository "$PWD" \
  --output /absolute/new/capacity-reproduction \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --inputs-sha256 816c2ed1bdbdd096b29f0c6fa6e19cd0b73a01e72a78513c35e79b2c86616840
```

The command verifies 96 published repository resources, restores the union20 complete source, applies the already-published audit8 delta, and reruns the original placement controller. Only that controller's parent and output paths are rebound. The complete owner-plan bytes must match the original qualified plan. It restores all 60 files (44 native source/manifest files, 13 client modules, two build helpers, and the client index), starts 42 compiler processes and one linker process with no cached objects, and requires all 42 objects and the final image to equal the qualified outputs.

The same command restores all archived execution records and repeats the complete 40-case/160-stream byte comparisons. It does not execute Torch or rerun native tensor cases; those original executions and their process receipts are preserved in the evidence archive. Its report explicitly separates the fresh cold build from the preserved runtime qualification.

To restore source without compiling, run the same package's restore.py with --repository, --output, and the same --inputs-sha256. It creates a sibling .work directory containing the full union/audit/placement process history. Existing output paths are refused.

## Exact identities

- Runtime: 13,021,930 bytes / d66a3924aa916189cf59d3ffbb6f9b439fc34ac826ace2fb9491bd29b3a44d28.
- Manifest: 8,004 bytes / 320ac03ae1ca23daf80564fc4b78e833d9fe2d21856129091dfd11a3c586a8eb.
- Native image: 14,946,304 bytes / 286364b9a2ea566dbcd3b10a4f5ad8f1d4deac86ba346c68a643a296bcc37fb2.
- Compiler: 729,088 bytes / b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f.
- Linker: 450,560 bytes / 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.

## Evidence

EVIDENCE_INPUTS.json binds the complete encoded/compressed/tar archive and each ordinary file member. restore_evidence.py checks all sizes, digests, names, member counts, and complete output bytes before reporting success. It never executes a restored program. The archive retains old32/new32/old8/new8 in full, original placement and owner-plan records, source/cold qualification, the complete regression proof, original process states, and complete nine-field physical identities.

Duplicate cold tool/object/image/source/link-input files are listed with exact size, digest, and physical identities in audit/native-products-not-duplicated.json. They are recreated and checked during the public cold build; they are not duplicated in this compact evidence carrier. All case outputs and complete request/response streams are included without filtering.

The source chain depends only on the two already-published namespaces rankn_empty_untracked_nograd_union20_r40_v2 and rankn_two_pass_audit8_delta_r40_v1. It does not depend on an unpublished working-directory source tree.

## Verified public-entry execution

The exact command above completed with exit zero and a complete durable process record. It reconstructed all 60 source/client/helper files, cold-compiled all 42 objects and linked the identical qualified image, restored all 1,261 evidence members, and passed all 40 preserved-case / 160 complete-stream comparisons. QUALIFICATION.json and qualification/ retain the complete public report, source-restore report, fresh native build report, preserved-evidence report, exact invocation, and terminal job state.
