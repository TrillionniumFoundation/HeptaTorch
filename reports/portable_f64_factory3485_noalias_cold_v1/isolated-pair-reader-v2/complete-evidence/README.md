# Explicit isolated full-pair reader

This new package preserves the complete original binding source and invokes its
single-binding CLI four times in separate ordinary Python processes, in the
original first/second/96-artifact/first/second order. It does not edit the old
consumer or cold receipts. The original pair605d timeout remains a failure.

The aggregate deadline is 1200 seconds, with the original 15-second cleanup
reserve. Parent soft address-space plus active child hard address-space ceilings
sum to the original 4 GiB; both run on one CPU. Original source audit hooks remain
inside each finished child. No compiler, application native or Torch is executed
by this reader. All four complete reports and original process streams are kept.

The main JSON retains every original pair field. It is generated and verified
through exact canonical JSON byte rendering, including both complete original
reports; JSON bool/int, int/float and signed-zero distinctions are preserved.
Pure verify_execution reads all four reports without caching them in Inputs,
checks complete source/sidecar records and actual96 result, and reconstructs
every main-result byte. No source replay or permanent hook runs in this API.

Actual finite results: 55 positive / 22 rejected serialization, custody and
ordinary-process controls; 2 positive / 32 rejected process/plan metadata controls.
Three benign Python children exercise success, failure and timeout preservation.
These are source controls, not four production binding executions or pair PASS.
Original and corrected plan-budget consumer files and reports remain preserved.

The existing unchanged single-binding cProfile job6178 is independently tracked;
its SSH transport errors do not establish its terminal state or pair qualification.
