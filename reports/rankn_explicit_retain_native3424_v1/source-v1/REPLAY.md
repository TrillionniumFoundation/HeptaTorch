# Reproduce the complete retained native application source review

The 24-file production roster is immutable Git blob `5fca9bca49503dcfb52532278fab954a740d949c`.
All files remain source candidates until the real workflow admits their complete reports.
Five semantic core files are byte-for-byte identical to publication
`4756e7f7e87cd7dbfc9287ed2fa4c6e618000708`.

The final package contains the complete candidate subject, all generator code,
the complete review program, a bounded input loader, and the entire expected
source-review result. It references full immutable blobs for every old and new
input; no HIA VM or whole Owner reconstruction is needed.

## Hosted JavaScript interface

`readBlob(sha)` must return the full UTF-8 string of the specified Git blob from
TrillionniumFoundation/HeptaTorch. The input loader rehashes all 49 input roles
(45 distinct blobs). Its optional `suppliedByBlob` map permits already received
whole bytes; every reused string is rehashed, and the receipt distinguishes
cached bytes from fresh reads.

```javascript
const evaluate = raw => new Function("return (" + raw + "\n);")();
const result = await evaluate(bundle.complete_review_invoker)(
  bundle,
  readBlob,
  suppliedByBlob  // optional; all values are complete original strings
);
```

The invocation calls:
`reviewRetainedNativeApplication(subject, completeParents, completeCurrent, retainedInputRaw, identity)`.

It runs the entire construction again and compares every byte of all 24
candidate files. It then independently replays 30 complete forward/global/
coordinate inverse ledgers and checks 85 unchanged complete definitions.
The existing Python AST/CodeType and compilation gates remain in the actual
source-admission stage; this hosted review does not claim to execute Python.

The exact complete output must be 372,969 bytes with SHA-256
`b6b000af2d18af1516e6933a4ce00bfb547bdf671f3c34ccb43c29fe1ed16a5d`.
The invoker also fetches and compares every byte of the frozen result
`a28ee3370e273e5695106d3cb666533aa2d503fb`.

## Real execution still required

The fixed source remains a0eb3424, 11,231,517 bytes. The workflow keeps the
original 62-unit/two-cold producer, 126 compiler/linker children and all budgets.
Only the original runnable retained fixture0 is selected: 349 public commands
plus initialization per native process; two native processes and one pinned
Torch numerical process are planned. The expected 700 wire frames, 812 complete
Owner observations and 314 complete tensor comparisons are never substituted
for real process output.

Actual native growth is recorded from the real process. The source VM's two
internal retries are not an extra request or an acceptance count. The original
private Torch wheel, AVX2, one-thread, complete input custody, empty stderr,
both EOF, raw transport, whole CAS and failed-stage archival remain mandatory.

Both semantic RuntimeError events retain all six actual Torch gradient bindings
before and after the error. The strict native/reference comparison may report a
real side-effect incompatibility. No failure-state cleanup is used to manufacture
agreement.

The author result is SOURCE-only. Python, HIA VM, compiler, native and Torch
execution are all false for this review, and qualification remains HOLD.
