# Ordinary F32 unary/nograd: local static sharing capsule

This capsule preserves the complete static proposal for sharing the ordinary F32 loop in half_neg_previous_unary and native_softmin_protocol_nograd_neg. Both wrappers retain their own valid_f32 and opcode success gates. The new helper is capacity_f32_unary_nograd_body_r46_v1, in the same scan3920v1_05 owner.

## Reproduce the local proof

From this directory, use Python 3 with only its standard library:

    python3 -I -B -S replay_local_static.py --output /tmp/unary-nograd-static-check

Use a fresh output directory outside this package. The command checks every package member, byte count, hash and mode. It runs the original whole-function transform and both original verifiers, then runs the separately written independent checker. Their complete outputs must reproduce the archived effect, guard and inverse files byte for byte.

The local proof covers 12 original body cutpoints, all 8 helper blocks, 10 complete wrapper-prefix partitions for each wrapper and 14 underlying guard partitions. The mode domain is every u64 equal to zero or every u64 not equal to zero. The same arbitrary mode value is carried along each loop edge. All original block arguments and opaque operation results stay symbolic.

The original descriptor and grad-field reads, allocation and allocation-failure test, tget then unary_value then put4 sequence, and record versus direct-return tails retain their exact order. The half-neg common-to-frozen context is an exact identity; the nograd context replays its original complete six-stage CFG projection. No floating-point value or memory sample is used to establish these relations.

## Qualification boundary

This is local_unary_nograd_whole_function_and_symbolic_effect_replay_v1. The local command does not call any source admission, ancestor gate, compiler, linker, native program or Torch. It does not reconstruct or qualify the full runtime.

The prior sealed full-tree reviews bind a static preview with 4,397 functions, 64 units and 24,161 external calls. They preserve all 4,396 old ABIs and owners, both complete 82-source/14-client forward and inverse maps, the original imports, DAG and 14 limits. The other 4,394 original bodies, 63 other units, all 14 clients and the six NLL components remain unchanged. The package keeps those prior receipts and full inverse data; the local proof is not a replacement source gate.

This unary/nograd proposal is separate from the binary and reduction proposals. There is no new image, machine-code saving, cold result or behavioral qualification. The previously measured common-image deficit remains 86,016 bytes.

## Complete evidence and history

functions contains the exact original and proposed HIA bodies and helper. code contains the unchanged transform, two original verifiers, two original parsers and the second independent checker. context contains the unchanged callers, guard bodies and exact called declarations. EVIDENCE_INDEX.json maps every archived role to both its original identity and its public member.

HISTORY.json retains 11 original jobs: five creator jobs, five independent-review jobs and one root acceptance. The original screen syntax failure and the independent checker's syntax failure, their full original streams, and exact repairs remain separate records. The initial review path-read failure is retained as an additional read-only event. No failure is reclassified.

LOCK.json fixes the complete public membership, byte counts, hashes and Unix modes. Original HIA, proof code and pure effect/guard/inverse bytes are unchanged. Archival operator locations and job, nonce, invocation and machine identities use a consistent explicit projection through nested JSON, hex and base64. All original u64 and other numeric values remain exact. The private handoff retains complete original files, the recomputed identity census and every whole-file forward/reverse projection.

Existing F64, high-rank, geometry and VM boundaries remain unchanged. Shared mixed-routing callers are included only as unchanged scope evidence.
