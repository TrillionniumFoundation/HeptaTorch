# Eight-stage SOURCE batch

This is an explicit binding of eight existing SOURCE producers. It runs their original public functions in order, records their complete readback identities, and provides a separate independent batch read. It does not construct an object, link an image, execute a native session, or grant numerical or compatibility qualification.

The fixed program is `9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36` (26346 bytes; SHA256 `3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa`). Its input is `fd69170cb6c7f1fe0836f079904e04a2698e4972` (249076 bytes; SHA256 `7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4`). The input contains 818 exact path identities, 103 Python files, and 96,661,972 declared bytes. These counts describe the runtime dependency list. This package's small static review does not reread those complete runtime bodies.

## Exact changes from the v2 draft

The complete derivation retains the 24,503-byte v2 file and records three unique literal regions, with full forward and inverse equality:

1. Replace the unbound description with the bound SOURCE-only description.
2. Bind the last two rows to the complete BatchNorm and seven-function program, input and READY identities. The first six rows and the Conv base remain byte-for-byte identical.
3. Add `@contextlib.contextmanager` to `deadline`.

The decorator corrects a real draft entry defect: the original function was a generator, while `main` used it in a `with` statement. The earlier limited v2 review did not catch this. The final review checks the actual import, decorator, unchanged generator, and complete `main` context together. It does not claim that the old draft executed successfully.

Seventeen complete Python definitions are unchanged. The eighteenth, `deadline`, gains only its decorator; all eighteen statement bodies, including nested definitions, remain identical.

## Original stage interfaces

Each original stage still binds six values: repository root, parent module, shared reader, parent binding, original input, and original input fact. The batch itself returns five values: root, reader, batch input, batch input fact, and the ordered tuple of original stage bindings.

| Original stage | Original run/read positional arguments | Predecessor binding |
| --- | ---: | --- |
| remaining | 13 | conv_binding |
| parameters | 14 | remaining_binding |
| pool | 15 | parameters_binding |
| dropout | 16 | pool_binding |
| gather | 17 | dropout_binding |
| pure-shrink | 18 | gather_binding |
| batchnorm | 19 | pure_binding |
| closed-round | 20 | bn_binding |

The batch uses each actual six-value binding followed by all preceding physical directories and that stage's output. It neither substitutes a summary for an original read nor constructs a synthetic parent state. The first predecessor is the original twelve-argument Conv producer.

The physical scope must already contain these six independent original outputs:

`main-recovery`, `source`, `client`, `adamw`, `fourteen`, and `conv`.

A run creates fresh sibling directories `remaining`, `parameters`, `pool`, `dropout`, `gather`, `pure-shrink`, `batchnorm`, and `closed-round`. Its own report lives in `source-cascade/REPORT.json`. The scope must be separate from the repository and all original roots remain distinct.

## Run and independent read

`bind(repository, input_path, input_sha256)` returns the five-value batch binding.

`run_source(bound, scope, output)` calls all eight original runs. Each original run retains its original complete internal read, and the wrapper also invokes the original reader independently after that run. The complete original result must equal that readback. The wrapper saves and completely rereads its batch report, then returns:

`PASS_SAVED_EIGHT_SOURCE_STAGES_REQUIRING_INDEPENDENT_BATCH_READ`

with `independent_batch_report_recomputed=False`.

`read_source(bound, scope, output)` independently calls all eight complete original readers again, reconstructs the whole batch value, and compares complete saved bytes and the strict JSON value. Only this function returns:

`PASS_COMPLETE_STOPPED_EIGHT_SOURCE_STAGES`

with `independent_batch_report_recomputed=True`.

The run and read statuses intentionally differ. A caller must require the independent read result; it must not treat the saved run result as stopped admission or require the two batch return objects to be equal. The equality gate inside the run concerns each original stage's run and read, whose original contracts do return the same complete result.

All source82/client14 checks, original report facts, existing physical checks and fourteen toolchain limits remain in the frozen stages. Each failure retains its phase, type, message and full traceback. A secondary failure while saving FAILURE.json adds a note and does not replace the original exception.

## CLI and deadline

Run and read are separate invocations of the same command:

```text
python3.12 -I -S -B <repository>/continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py
  --mode run|read
  --repository <repository>
  --input <repository>/continuation/main64_final_source_cold_v1/source-cascade-v1/input.json
  --input-sha256 7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4
  --scope <existing-independent-scope>
  --output <scope>/source-cascade
```

The CLI installs the original 600-second process-wide ITIMER_REAL context before binding and keeps it through path resolution and the entire run or read. A caught alarm leaves a permanent failure flag. Normal completion checks elapsed monotonic time. The original handler and timer are restored in `finally`, and success stdout occurs only after normal context exit.

The imported `bind`, `run_source`, and `read_source` functions do not install this timer themselves; the CLI's `main` owns it. Existing outer supervision still needs to apply its own declared process contract when using a different entry.

Actual batch duration is unmeasured. The 600-second cap is unchanged, and this package does not claim that the full recursive work fits it. The wrapper makes eight original runs and eight added original reader calls during run, then eight original reader calls during the separate independent batch read. All work internal to those original functions is unchanged.

## Verification and publication

The author performed 8,472 deterministic JavaScript static checks over 34 complete small files totaling 4,999,005 bytes. The sealed entry reproduced the complete finding bytes. These checks cover all nine P/I/READY groups, the original draft, final program/input/derivation, the exact 818-path descriptor union, all real 13–20-argument signatures, and the decorator-to-context relationship. No Python, physical SOURCE batch, cold build, native session, Torch run, or successful fixture was executed.

Replay API: `Function(entryRaw)()(IO, H)`, using the complete `replay_review.js` identity in READY.json. The author of this binding also authored this static review; root performs the independent final review.

The path lease is against published commit `7ff508c4ae0bcd1fb39654c7d17013aed42c0723`, tree `426869b5874b75b96a5b45b69ae929be7fecc3bb`. It verifies Git tree entries without loading large SOURCE bodies. New package files and the prior rules file are explicit payloads. Only root writes refs. No workflow or producer-selection file is created here.
