# Execute the public192 source context before reporting admission

This is an exact one-site successor of the complete original 33-stage runner.
Its public192 callback previously returned a `_GeneratorContextManager`.
Creating that object did not execute the frozen reader's nine source bindings,
whole-wrapper derivation comparisons, or its cleanup block.

The successor enters the same unchanged observer with `with`, waits for the
context to exit, and only then returns a small source-only observation. Every
original assertion and all other runner bytes are unchanged. The complete
16,124-byte predecessor and 16,271-byte successor, exact forward/inverse
applier, observer, and complete control executions are included.

## Exact source identities

- Original runner: `652231b2db3d9a602c4743045f535b1dcf1a1119846e0ff184d5e2314acb4511`.
- Successor: `ae86d59839b3b55ba84ef24c2095c742fe36bb663ba1ff14556efb564f6e8b72`.
- Original actual observer: 19,459 bytes,
  `7d2932e4c83e4f535af31e0ac30c4d55b71b82ccd9a860ba5d6e493d84692f3c`.

The captured main-tree observer is also retained separately as a read-only
comparison input. It is not substituted for the actual derived NG observer.

## Actual controls

The unchanged original stage function and exact old/new callback bodies were
executed in 16 controlled calls. Normal entry/yield/exit succeeds with the new
callback. Errors before yield, after yield, in cleanup, an empty generator, a
second yield, a BaseException, and a non-context object all cause the new
stage to fail. Managed module/path/bytecode state is restored.

The old callback reports source PASS in all eight controlled cases while
never entering the manager. Those raw PASS rows are preserved as evidence of
the bug; they are explicitly **not source admission**.

These controls are separate from the real source-input attempt below. The
controls do not stand in for actual source binding.

## Actual frozen-input attempt

The original 32,185,208-byte CPython 3.12.16 executable
`56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574`
executed the real old and new callback against the unchanged NG candidate.

The old callback again reported PASS while producing zero reader events,
zero input-bind events and zero derivation results.

The new callback actually entered the reader and bound the existing inputs.
It failed after 17.45 seconds when the frozen configuration required the
missing historical native file:

```
/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/native-first/heptatorch
```

The complete attempt ended exit 1 with 213 stdout bytes, zero stderr bytes,
both EOF markers and an authoritative durable terminal. It captured 1,538
complete observed input files, including 1,524 registered inputs, and
rechecked all captured byte contents and physical identities unchanged.
The missing file was not fabricated or restored at its old path.

The real invocation therefore has status
`BLOCKED_REAL_PUBLIC192_SOURCE_CONTEXT`. It never reached the actual
derive736 comparison, so no real derive success is claimed. The module/path
cleanup checks passed. No tensor executable, compiler, linker or Torch
process ran; a source-only audit hook rejected such child launches/imports.

## Public verification

Run the portable reader with a new output directory:

```sh
python3 -I -S -B verify.py --output NEW_EMPTY_OUTPUT --restore --replay-controls
```

It checks every public file, part, complete XZ/tar member, observed-input
mapping, and source forward/inverse. Restoration uses new physical identities
and never writes to the historical absolute paths. Control replay uses the
same complete source files in a new directory. Its complete raw reports are
kept separately; a stated semantic projection is compared rather than
pretending that relocated traceback bytes or elapsed times are identical.

The reader does not run the historical full33 candidate or native runtime.
A future actual public192 binding needs a complete explicitly prepared
current candidate and all of its real inputs.

## Scope

This patch closes the lazy-context execution bug. It does not close the
observed missing-input failure. The historical full33 result was on an older
source and does not qualify a newer candidate. All 33 stages, original35,
public192 numeric qualification, default promotion, universal owner claims,
and the complete PyTorch rewrite remain unqualified by this package.
The original 1,200-second / 2-GiB / 100%-CPU request was retained; no compiler,
GuardVM, numerical population or resource limit changed.
