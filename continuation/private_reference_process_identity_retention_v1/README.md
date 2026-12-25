# Original private-reference process identity retention

This is an unconnected SOURCE candidate for the original helper at commit 8812648aa82c594cd7b40044734fc4c21b5e5039. It is not a new test entry, workflow, installation, runtime result, or environment-policy change.

## Exact change

The complete 6,860-byte original private_reference.py becomes 7,329 bytes through one 469-byte insertion in begin. Immediately after the existing second custody.actual_process(script) call and before the existing strict assertion, it calls the existing C.save API to persist:

- initial_process: the existing initial object;
- receipt_actual_process: the existing receipt["actual_process"] object;
- actual_process: the existing second actual object;
- expected_process: the exact existing dict(initial, environment=dict(initial["environment"], **ENVIRONMENT_UPDATES)) expression.

The file is private-reference-custody/process-identity-observation.json inside the same fresh output scope. Its schema and observation-only status do not indicate success; qualification_granted is false. No runtime example or fabricated identity record is included.

## Collection and persistence boundary

The original identity has exactly the existing 12 top-level fields: schema, name, pid, ppid, argv, cwd, python, script, flags, python_runtime, platform, environment. The python/script identities retain path, bytes, SHA-256, and mode. The six original flags are unchanged. The new insertion does not call os.environ, getenv, actual_process, filesystem readers, or any additional process collector. It serializes only objects already held by the original program. The complete original record_reference already records its actual_process in reference-inputs.json before this assertion.

For the audited caller adapter, C.save uses the unchanged 16 MiB member bound and original exclusive xb write, flush, fsync, complete byte readback, and original physical identity checks. A failed or oversized write remains a failure and can stop the candidate before the original assertion. No exception is pardoned.

## Unchanged strict contract

The original complete two-conjunct assertion and its error message remain byte-identical. All imports/constants and every other byte outside the insertion remain unchanged. The complete finish and read functions are byte-identical, including their process identity and stopped-reader checks. Original sampling calls, source and installation checks, numerical populations, supervision/stop code, and limits are not changed. The separate step 47 optimizer/a native process is untouched.

## Evidence and limitations

The existing run 51730739643 / job 159923686463 contains visible failures at this assertion in steps 54–56. The retained small diagnosis distinguishes them from step 47. The exact differing identity field or environment key has not been determined from a complete original receipt, initial object, and second actual object. This candidate does not infer or reconstruct those historical values and does not accept any extra environment key.

Only immutable blobs are prepared. Existing helper paths and their fixed caller manifests are not modified, and no workflow points to this candidate. A later authorized integration must explicitly bind the complete new helper bytes and decide how to retain/read this small diagnostic in the existing bounded evidence channel. Such integration, console visibility, CPython compilation/import, and actual execution remain pending.

## Reproducible source review

Load replay.js and invoke Function("return " + raw)()(IO, H). The entry reads the complete fixed inputs and repeats 112 static checks over eight whole files (192,233 bytes), then requires byte-for-byte equality with source-review.json. This verifies the complete forward/inverse source edit, original function boundaries, unchanged assertion, exact old writer chain, and collection scope. It does not run Python or test any new population.
