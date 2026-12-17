# Retained nonleaf optimizer96

This is a separate, source-only suite until the actual stages below complete. It does not change or inherit qualification from Saved105, AD48, or SGD/Saved56.

The frozen population contains 80 core cases and 16 special-value cases: 96 cases, 320 events, 160 backward calls, 112 forwards, 80 optimizer steps, 32 zero-to-None calls, 32 in-place zero calls, 16 Saved-version errors, and 16 genuine unretained nonleaf optimizer-constructor rejections. Every successful backward uses retain_graph=True.

The optimizer parameter is the retained neg/square target itself. A separate unretained square consumer saves the target only for the Saved-refusal cases. After SGD(target), the next consumer backward must refuse before propagating to the retained target; the complete actual parent/target/consumer/gradient and held-gradient states must remain equal across that refusal.

Eight existing whole F64 rank0..4 geometries retain their original rank/count/storage bounds, including empty, zero-stride singleton axes, offset, and vector9. Sixteen additional vector9 recipes use complete literal raw64 operand and seed matrices at exact binary32 +0, -0, 0.125, and 1.0 learning rates. No expected arithmetic, NaN payload, sign, Version, or layout is synthesized by the host.

The original full Saved105 and SGD56 collectors, snapshot/identity helpers, process supervisor, P8 12567-installed-member/13337-wheel-member reader, and resource supervisor remain pinned whole files. The new collector restores the entire old effective collector by explicit inverse. It preserves all old observation, gradient-object, held-value, and release checks, changes the optimizer parameter to target, and adds the full consumer state. The same existing D Oracle lock is checked by device/inode and opened without following symlinks; its actual acquisition is nonblocking. The whole original lock source is retained in the inverse.

The known original537-byte empty-layout warning is admitted only by its exact full message/format, event identity, shape/stride, and three whole current physical Torch source files. All96 cases must themselves reproduce the declared full event and warning census. Unknown warnings or changed source/physical identities fail. This does not reclassify the original strict56 warning failure.

Current state: literal/source construction and JavaScript full forward/inverse checks only. Actual Python source checks, fresh Torch reference, six-layer paired admission, native96, and complete raw replay are pending. No 3150 numerical qualification is asserted. The original Model remains all84 descriptor words and all8 live tables; gate implementation is being completed separately.
