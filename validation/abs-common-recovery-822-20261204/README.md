# Abs recovery: actual 822-function candidate evidence

This records the new common-image abs adapter on an independently cold-built 822-function HIA candidate. Actual locked Torch comparisons passed 988 cases, 68,838 elements and 7,699 native frames. The archive contains the complete cold build, original source/unit/object/ELF bindings, all archived build inputs, all requests/responses, actual Torch observations, owner/resource controls and launch/process receipts. Every archive member was reopened and compared byte-for-byte with its unchanged original file.

Both real RLIMIT_AS failures returned status 3 with complete owner rollback; restoring the limit made the identical request succeed. F32 failed on the fifth allocation attempt and F64 on the second. The recorded controls distinguish six inherited F64 view-constructor refusals and one F64 grad-constructor refusal from executed F32 unary layout/grad guards. Ten invalid/stale/dtype/prefix controls, two contiguous aliases and two local-reference chains also ran.

The first new qualifier used an incorrect Half dtype ID and failed after its positive matrix. Its raw failure, old qualifier bytes and command record remain in the archive. The corrected fixture uses the frozen protocol IDs F16=5 and BF16=6, then reruns the entire qualifier. The numerical comparator and expected abs refusal remain unchanged.

The scope is the stated abs matrix and controls on this exact 822-function image. The unavailable old local adapter commit is not credited; final common-image qualification is recorded separately. Bootstrap and locked environment receipts are in commit 99adc68d93b1bc6f9a16b3f69f0bd5711687630b.
