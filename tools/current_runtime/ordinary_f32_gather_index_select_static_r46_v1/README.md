# Ordinary F32 Gather / IndexSelect: local static sharing capsule

This capsule preserves the complete static proposal for sharing the indexed-copy suffixes of gather and typed_index_select_previous. Each wrapper keeps its own valid_f32 success gate and every existing wire-validation prefix. The private helper is capacity_f32_indexed_copy_body_r46_v1, in the same scan3920v1_19 owner.

## Reproduce the local proof

Use Python 3 with only its standard library:

    python3 -I -B -S replay_local_static.py --output /tmp/gather-index-select-static-check

Use a fresh output directory outside the package. The command checks every member, byte count, hash and Unix mode. It runs the unchanged transform, original typed/opaque verifier and self-guard verifier, followed by the separately written independent checker and its unchanged symbolic interpreter. Their complete effect, guard and inverse outputs must reproduce the original records byte for byte.

The proof covers 31 original body cutpoints, all 24 helper blocks, two complete prefix partitions for each wrapper and 14 underlying guard partitions. Mode zero represents Gather; every nonzero u64 represents IndexSelect. The same arbitrary mode value stays on every carrying edge. Original block arguments, loop states, read buffers, mutation buffers and opaque results remain symbolic.

IndexSelect reads count at every loop test, including exit. Gather keeps its precomputed count. Both metadata descriptor reads remain distinct. The owner read follows allocation even when allocation returns zero. The IndexSelect shape-copy loop, checked operations, allocation-failure branches, tget/put4 sequence and record order retain their original relationships. No floating-point or memory samples establish these relations.

## Qualification boundary

This is local_gather_index_select_whole_function_and_symbolic_effect_replay_v1. The local checker does not call a source admission, ancestor gate, compiler, linker, native program or Torch. It does not reconstruct or qualify the whole runtime.

Prior sealed reviews bind a static preview with 4,397 functions, 64 units and 24,151 external calls. They preserve both complete 82-source/14-client forward and inverse maps, all 4,396 old ABIs and owners, imports, DAG and 14 resource limits. The other 4,394 bodies, 63 units, all 14 clients and six NLL components remain unchanged. Owner 19 has 224 signatures and 4,826 instructions. These are source counts.

The package contains the full recorded common4392-to-frozen context for both functions and its complete whole-text reverse relations. The local checker binds those receipts without rerunning the ancestor transformations. The original typed parser is retained alongside the readbuf-only syntax extension and complete inverse required by the actual wrapper ABI.

This proposal remains separate from the binary, reduction and unary proposals. There is no new image, machine-code saving, cold result or behavioral qualification. The previously measured common-image deficit remains 86,016 bytes.

## Evidence and history

functions contains the two original bodies, two wrappers and shared helper. code contains the exact original transform, two verifiers, original and readbuf parsers, independent checker and unchanged interpreter. context contains complete unchanged callers, guard bodies and called declarations. EVIDENCE_INDEX.json maps every archived role to its original identity and public member.

HISTORY.json preserves ten original jobs: seven creator/intake/seal jobs, the independent review and seal, and root acceptance. The original readbuf parser failure and screen-membership lookup failure retain complete streams and exact repairs. The independent review passed on its first execution; its unlaunched executable-path validation rejection is a separate record. The pre-existing Bernoulli HOLD is archival evidence only, with no new transformation or execution.

LOCK.json fixes complete membership, hashes, sizes and modes. Original HIA, proof code and pure effect/guard/inverse files are unchanged. Archival operator locations and job, nonce, invocation and machine identities use one explicit projection through nested JSON, hex and base64. All original u64 and numeric values stay exact. The private handoff retains original bytes, the recomputed identity census and every whole-file forward/reverse projection.

Existing F64, high-rank, geometry and VM boundaries remain unchanged. Upper mixed-routing bodies and historical HOLD material are included only as unchanged evidence.
