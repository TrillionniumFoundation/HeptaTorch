# Current975 interface compatibility review

The reviewed same-live-job integration remains compatible with the provided
18,227-byte stable SGD workflow and the current 21,290-byte pending3043 workflow.
No production change is required by this review.

The review reads 29 complete local snapshots and checks 82 assertions. It reads
the pinned current PROFILE and control modules; it does not copy/rebuild the
whole110 source tree, run native models, call Git, or call H. The current pending
current110_ci.py is66,097 bytes /
ff5cc4426972d9c9ff9fb01280dfc25750ad4dbcab7c9beccdcc0eef10936796.
All five copied restore/source/toolchain/native/machine CLI bodies and step
timeouts remain byte-identical in all three workflow snapshots.

Current PROFILE is21,724 bytes /
f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431.
It declares110 complete source files,4470 functions,44441 blocks,210404
instructions and64 units. The new975 shared admission has the same whole
PROFILE, supervisor21946 and machine42267 identities. Both original reference
producer pins match root's complete committed reference-controls snapshots.
The native975 service deliberately calls its standalone pipeline/driver; it
does not require a native975 subcommand in current110_ci.py.

The one extra sparse entry in the pending native workflow is
tests/current110_original3043/. It is intentionally unnecessary for this
reference job. All new driver file reads of ORIGINAL3043 declarations are
inside the explicit original3043 stage branch; no such stage is dispatched.
The old native syntax command only parses pending workflow shell blocks and
does not execute them or open their runtime3043 input files. All ten Makefile
includes and every required core/reference/native975 sparse dependency remain.

The local root checkout has only READ_REFERENCE_REPORTS.py expanded under the
reference-control directory. That partial-checkout fact is not treated as a
committed-file absence: producer bytes were verified from root's supplied
reference-controls directory, and the proposed sparse inventory includes the
whole production reference directory. No Git lookup was used.

The original reference256MiB collector, original numerical200MiB logical and
allocated output limits, and new independent1GiB artifact transport remain
separate. Both native975 roots and the entire native/source/object/image tree
are captured only in the second always artifact. Actual output size and all
execution verdicts still require the next live CI run.

The argument audit statically expands literal argparse loops such as the
supervisor's package/compiler/linker/output loop; it executes no producer.
These conclusions are limited to the complete pins in the report. A future
PROFILE/HIA or control change requires a new explicit check.
