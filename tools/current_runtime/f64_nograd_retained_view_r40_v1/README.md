# F64 retained no_grad view audit and stale metadata

This capsule contains three complete HIA function changes and a thin Python metadata binding. The standalone candidate exactly matches every frozen semantic field of `alpha-f64-viewcross-0012`. The original twelve-case population remains **9 PASS / 3 FAIL**, with all twelve native lifetime checks and the complete saved-frame replay passing.

## Native changes

1. `to_view_audit` extends the existing no_grad-created view dtype admission from F32 to F32 or F64. It retains the remaining binding, UID, Storage, VersionCounter and reference-count checks.
2. `f64mmad2806_previous_f64ad_node_valid` preserves the original retained-child path. Only when that path fails and the child flags are exactly 9 or 11 does it call the complete `f64leafview_valid_v1` validator. Its original root UID, shared Storage, shared VersionCounter, snapshot and retained-count checks still execute.
3. `to_view_refresh` distinguishes the existing stale no_grad-created F64 branch using status **64115**. The branch still requires creation bit 8, a valid base binding, a tracked view, enabled grad mode and a stale version snapshot. Other dtypes retain status 6. The dirty-history portion of the function is unchanged.

64114 was rejected before dispatch because the published F32 overlap-backward implementation already owns it. That unexecuted draft and its conflict record are retained. The new 64115 allocation followed whole-source and qualified-frontend decimal/hex census checks coordinated by ROOT.

## Frontend behavior

The candidate frontend has `_tensor.py` 74500 bytes, SHA256 `19d15c35848056ef63b9ca5dbef296d080c826d6f86b113046a67671dd022399`. Only `Tensor.metadata` and `Tensor.is_leaf` change; one private metadata subclass is added. The other 140 existing functions and the other twelve frontend modules remain byte-identical to the fixed a821 predecessor.

Physical shape, stride, storage, dtype and tensor-byte reads remain available. Accessing `is_leaf` on the dedicated native stale result raises the exact frozen Torch RuntimeError. The frontend performs no tensor-element computation and does not infer this state from generic error status 6.

Use the three exact frontend literals when combining this change with newer frontend APIs. Replacing a newer complete frontend with the standalone candidate would discard unrelated changes.

## Source identity and placement

The source audit begins with runtime 12787246 bytes / `a88eba593f2c84cb052340df0833ff10405cbf969012c525d969258fa0d8f46b`, the fixed joint-d6dd source with ROOT's F64 no_grad fill admission. The two audit changes produced 12788419 bytes / `4e6464a3e731e6ceacaa3380aa085d1b255bd096e94da206a0fc0a0a798a2858`. The stale-status change produced 12788828 bytes / `0c00357a19c3e4bb4b36da6456d602ecab95a986cdabb375f9219c989cacee5c`.

All three complete function replacements reverse exactly to the pinned starting runtime. The remaining 3902 function bodies are unchanged. The candidate has 3905 functions, 36 units and 3916 global exports.

Two whole-function moves retain their complete bodies: `f64dag_queue_find_v1` moves from unit 03 to 02 in the audit stage, and `native_softmax_exact_maximum` moves from unit 17 to 05 in the stale-status stage. The latter offsets the added dtype read. The actual ELF census is **32768 external relocations**, and all fourteen original build limits remain fixed.

## Actual qualification

Durable job `1a29e7c981c-d253-b647` exited zero with authoritative complete, durable and terminal-confirmed metadata. Its complete stdout/stderr are 1815/0 bytes with both EOF markers. The run executed 36 compilers and one linker, followed by the original twelve-case collector, its unchanged strict comparator, and a complete replay of the saved native frames.

The candidate image is 14716928 bytes / `ea2d90b3b883145b556bb00bb06f0a1e20037c1b5bd318372e1f9c8af6e83ad1`. The original comparison checks 5546 fields and exact logical bytes, exceptions and warning messages. There is no numerical tolerance, NaN normalization, signed-zero normalization or dropped expected field.

The remaining failed cases are `alpha-f64-viewcross-0006`, `alpha-f64-viewcross-0010` and `alpha-f64-viewcross-0011`. Their original differences are preserved in `qualification/comparison/differences.json`. They belong to the independently tracked rounding, gradient scheduling and retained-history work. All eleven observations outside case0012 retain their prior semantic and native-lifetime fields exactly.

All twelve sessions pass pre/post cleanup audit and public-handle revocation. The 1957 saved frames and 2664 commands replay to identical complete observations. Case0012 preserves both successful base mutations, their aliases and version transitions, both backwards and their gradients, and the exact stale-view metadata error.

## Evidence and integration boundary

The candidate, its exact input snapshots and evidence live in an owner-only persistent namespace under `/home/qq/HeptaTorch-work/f64-nograd-retained-audit-r40-v1/`. Historical missing paths were not recreated. The qualification and seal recheck complete bytes and all nine physical metadata fields. Full raw traces, the large qualified report and original SDK records remain in the private evidence inventory; the public capsule includes original phase requests, terminals and complete streams.

The frozen reference bytes and original observer/comparator are reused unchanged. This run executes no Torch process and makes no production-oracle qualification claim. The source and frontend literals are intended for exact integration with newer sources, including the separately owned dirty-history change. Any integrated native image and frontend require their own explicit product contract and actual tests. The original twelve-case population is not fully passing, and the broader PyTorch rewrite blockers remain open.
