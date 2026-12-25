# Loss-reduction local static increment

This capsule contains the original L1 and MSE reduction functions, two wrappers and one proposed shared loop helper in scan3920v1_05. It includes the unchanged transform, typed verifier, self-guard verifier and pure parser dependencies, together with the complete static evidence and failure history.

## Run the local check

Use Python 3 and a fresh output directory outside this package:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/loss-reduction-local-static-check
```

The local checker verifies the exact package inventory, recreates the two wrappers and helper byte for byte, and recomputes the original complete effect, whole-inverse and self-guard proofs. It checks 17 original body cutpoints, all 10 helper blocks, 12 wrapper-prefix partitions and 14 guard partitions. Mode is classified as zero or any nonzero u64, with arbitrary typed block inputs and opaque call results. The MSE dense branch and its existing summation callee, the sequential accumulation, the optional division and the final record call retain their original order. The two existing common-to-frozen whole-function CFG projections are also replayed locally.

Every memory operation and floating-point call is an ordered opaque event. Geometry is an unchanged opaque boundary. The local checker uses only the Python standard library and does not run external programs or network calls.

## Qualification boundary

The command is a local static replay, named local_loss_reduction_whole_function_and_symbolic_effect_replay_v1. It does not replace or invoke any original source admission, ancestor gate, compiler, linker, native program, Torch run or behavioral test. It does not reconstruct the full runtime.

The sealed prior full-tree reviews bind a static preview with 4,397 functions, 64 units and 24,160 external calls. They preserve all 4,396 old ABIs and owners, the full two-parent 82-source/14-client forward and inverse maps, the original imports, DAG and 14 resource limits. The other 4,394 old functions and 63 other units remain unchanged. Those are bound prior static receipts, not new full-source qualification from this local command.

This is the independent reduction candidate. It does not include the separate binary-sharing candidate or claim their cumulative qualification. No machine-code or image saving has been measured. The existing common image deficit remains 86,016 bytes (84 KiB).

## Evidence and original history

- functions contains exact before/after/new HIA and the two original common4392 context functions.
- code contains all five original transform, verifier and parsing modules without edits.
- context contains unchanged guard and caller bodies and exact called declarations.
- EVIDENCE_INDEX.json maps archived roles to their original identities and public members.
- HISTORY.json retains 12 original jobs, including both creator adapter failures, the independent reviewer's schema failure and the successful corrections. The root acceptance's final stdout had a controller-field identity mistake; its original stream remains intact and the separate correction record binds the actual controller bytes.
- LOCK.json fixes all public members, hashes, byte counts and Unix modes.

Original proof code, HIA and pure local effect/guard/inverse bytes remain unchanged. Operator paths and live job, nonce, invocation and machine identities in archival metadata use an explicit consistent projection, including nested JSON, hex and base64. Public and original hashes are recorded separately. The private publication handoff retains every complete original and the full projection inverse. All original u64 values, numeric fields and success/failure outcomes are preserved. No failure is reclassified.

The existing F64, high-rank, geometry and VM boundaries remain unchanged. Shared callers and guards are included only as unchanged scope evidence.
