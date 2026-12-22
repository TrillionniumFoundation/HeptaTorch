# Callback-safe gradient layout warnings

This finite increment moves the user warning callback outside the session gate and
the process-once lock. Native backward (57/58), partial-status validation, and the
60133 snapshot query still share the same session transaction. The once flag is
reserved before invoking the user callback. Complete old/new function bodies
and the complete source inverse are retained.

The candidate Tensor source is 72753 bytes with SHA256
44b9f69360ef960868a2233beb43fc1ea4f0125f3b67dc5ca4504dcbfdbf3aa4.
The other twelve modules match the historical warning frontend exactly.
The old 72217-byte Tensor source and its historical qualification remain intact.

## Actual bounded native controls

Six isolated controls used the newly rebuilt a8cf image and fixed 04ec runtime.
The old callback deadlock was reproduced under a six-second deadline; the
supervisor stopped and reaped its owned worker and detached native process.
The new callback completed a same-thread backward and a second-thread backward
on the same session, including a bounded join. Neither protected lock was held
during the user callback, and the process-once flag was already set.

Old/new ordinary warning-as-error controls and old/new real NativeError followed
by warning-as-error controls completed. Their recursively compared exception
type, message, cause, context, suppress-context flag, and caller filename/line
were identical. The real invalid-seed refusal was NativeError status 2; the
warning's context retained that NativeError. Gradient bytes showed two committed
accumulations before the warning and a third accumulation afterward. This is a
regression comparison against the preserved historical frontend, not a newly
captured PyTorch oracle claim.

The durable control job is 1a29d4c702b-d253-97fd: succeeded, exit 0, output durable
and complete, terminal publication confirmed, stdout EOF at 874 bytes, stderr
EOF at zero bytes. Five controls completed successfully and the preserved old
deadlock satisfied its explicit expected-timeout contract. All six cleanup
receipts were accepted. All watched inputs retained complete bytes and all nine
recorded physical identity fields.

The 2080 memory-format, 16 F32 warning, and 34 saved-gradient populations are
separate qualifications. Their old results are not transferred to this new
frontend. Any new 2130-case result must be recorded by the independent unified
entry. The six controls do not establish isolated warning behavior for every
dtype, all partial-commit errors, warnAlways, or every Python warning policy.
All seventeen global rewrite gates remain HOLD; no default is promoted here.

## Public originals and restore

Visible files retain the exact executed worker, harness, supervisor, frozen
case/configuration JSON, before/after identities, full report, and source edits.
Original absolute paths in the frozen configuration are historical evidence.
Do not recreate those historical physical identities or overwrite those paths.

Run the standard-library archive reader into a new directory:

    python3 -I -S -B originals/restore.py --output NEW_RESTORE_DIRECTORY

It verifies the fixed index, every base64 part, compressed archive, complete
member set, and each decoded member before returning PASS. It does not execute
Torch, native code, or recorded historical absolute-path commands.
The archive preserves all files from the new source proof and six native
controls, including complete request/response traces, the original timeout,
and twelve saved SDK request/raw/normalized objects for the control job.
SDK JSON is the actual returned object representation, not a claim to original
MCP transport bytes. This package does not repair or replace the earlier,
explicitly missing 251-record SDK cohort.

The separate 51-file historical public map excludes all nine private bulk files.
Those files and the callback-safe source are distinct public evidence scopes.
