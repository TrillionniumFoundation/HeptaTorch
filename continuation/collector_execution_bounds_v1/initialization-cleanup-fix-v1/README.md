# Collector initialization cleanup successor

This package corrects two cleanup windows in the published twelve-control outer supervisor and the source workflow context error. The original collectors, their fixtures, three 600-second child limits, strict EOF/stderr/exit/private-custody/numerical predicates, and original ProcessTree implementation are unchanged. The outer 3600-second execution, 30-second cleanup, and 60-second complete-stream sealing limits are unchanged.

## Cleanup change

The wrapper constructs a complete ProcessTree shell in a local variable before returning it to run_process. The normal original ProcessTree.__init__ still runs. Completion is tracked separately.

If launch has been attempted but normal initialization has not completed, cleanup creates a fresh complete shell without calling the failed constructor. It seeds ownership only from the kernel's current direct children during this invocation's exclusive launch phase. The prelaunch census requires no existing children. Exact start-time checks, pidfd signaling and the own-session refusal remain the original methods. A bare remembered root PID does not grant cleanup authority.

This covers both a partially initialized object and an actual spawned child whose Popen object was never assigned to the caller. Original failures remain failures even when cleanup succeeds. Unresolved cleanup cannot report a quiescent writer tree.

The first twelve complete SOURCE controls are retained. The thirteenth control includes two real child-process fault injections: partial original initialization and Popen creation followed by an exception before return. Both require the original error to remain recorded, forced cleanup to occur, and the exact child's /proc entry to disappear. These controls have not been executed in the authoring environment.

## Workflow correction

The earlier SOURCE12 run had no jobs and did not execute its controls. Its job.env used the runner context, which is not supported there. The three run steps now set the same absolute SOURCE_SCOPE through step.env; upload-artifact uses that absolute runner.temp path in with.path. No relative-path substitution is used.

The successor still has six steps, fourteen exact trigger/checkout paths, twelve physical runtime inputs, and a strict thirteen-row actual report gate. Four heavy collector workflows must wait for the new actual SOURCE13 controls. This package does not dispatch, rerun, cancel or modify branch references.

## Whole replay

Five complete before/after/inverse bodies and the eleven wrapper, four control, and eleven workflow literal edits are retained. Runtime input changes only the wrapper pin; the source manifest propagates the three new pins and the control population. Twenty-three original wrapper definitions are byte-identical. The original track_owned checks remain unchanged apart from ownership wording.

The saved derive-initialization-cleanup.js and fixed-input.json were reloaded and executed with all five fixed whole before bodies. All 157 finite checks passed. The entire 319958-byte return equals complete-forward-inverse.json, and all five outputs equal their separately saved whole files. This is source construction and replay, not CPython, controlled-process, native or Torch qualification.

To replay, call deriveCollectorInitializationCleanup(I, B, H), with B keyed by I.before[*].blob_sha and H.identity returning the three whole identities. Serialize with JSON.stringify(result, null, 2) plus newline and compare the entire saved return.

The independent source review c4296670f39768b786086aa99d8101c158f93a9b contains 91 finite checks of the final five-file interfaces. Its actual execution flags remain false.
