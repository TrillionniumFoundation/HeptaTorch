# Original resource-frame hardware observation feasibility

The source-bound resource gate requires the family word at state offset 4088
to remain unchanged throughout every original resource frame. Equal pre/post
Owner snapshots alone cannot establish this: an interior write followed by a
restoration would evade an endpoint-only check. The existing a38 gate continues
to reject the incomplete family proof.

`probe.py` investigates one possible independent observation mechanism. It
creates a new parent and grandchild. The grandchild changes its own aligned
eight-byte test word from 0 to 217 and back to 0. Only that newly created target
can be attached; no caller-supplied PID is accepted. The ancestor seizes the
grandchild, arms hardware data breakpoint slot 1, and requires both actual
hardware trap records and full eight-byte values in order. The ordinary parent
continues to use `waitpid(WNOHANG)` and must observe only its child's exit 0.

The probe retains complete ptrace return values, errno values, register and
signal-info bytes, debug-register readbacks, original-parent output, and exact
source identity. Permission failure is `UNSUPPORTED_NO_PERMISSION_CHANGE`.
It does not change sysctl, capabilities, process trace permissions, or any
existing test or native image. Cleanup is restricted to the exact newly forked
PID/start-time identities with pidfds. This is a capability experiment; it does
not execute HeptaTorch, prove a38's ABI, or qualify any original resource case.

The initial local own-child probe received EPERM; that environment was not
used for another attach attempt. The frozen desktop request subsequently ran
as original durable job `1a2885e63b8-774e-4c28` and exited 0. Its complete
6,922-byte report contains both actual TRAP_HWBKPT events, values 217 and 0,
the complete register/signal records, and the unchanged parent's sole exit0
observation. The original 202-byte stdout, empty stderr, durable terminal and
matching terminal witness are retained in `reports/family_watchpoint_r152_v1`.
`probe_readback.py` checks these complete files against the executed source and
frozen launch packet. Both source and report keep full-family qualification false.

If this mechanism is supported, a separate implementation must still bind the
actual a38 entry address, exact argument/return ABI, fresh trial state, every
entry and retry, every data event, and clean original native termination. No
source-only PASS is inferred from this prototype.

Primary interface references:

- Linux ptrace manual: <https://man7.org/linux/man-pages/man2/ptrace.2.html>
- Intel Software Developer's Manual, Volume 3, debug-register chapter:
  <https://cdrdv2-public.intel.com/843857/253669-sdm-vol-3b-dec-24.pdf>
- Linux x86-64 USER layout: `sys/user.h`; the probe uses the 216-byte general
  register record, debug-register array offset 848, eight-byte slots, and
  explicit `TRAP_HWBKPT` validation.

Run in an otherwise fresh output directory:

```text
python3 -I -S -B probe.py --output /absolute/fresh/probe-output
```
