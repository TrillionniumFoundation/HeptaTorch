# Fixed SOURCE own-main-thread diagnostic integration

This is an unactivated SOURCE-only candidate. It adds the already fixed bounded diagnostic wrapper to exactly the existing source-batch and source-batch-read commands. It does not change the HEADER Batch, Batch input, materializer, materializer input, original-object domain, SOURCE population, native executables or numerical cases.

## Execution boundary

The original Batch and input remain 061a2f8152c3c0cd783f9bc60d328b77e7903248 and 193fb0cbb183e095043abe046ca3c8a65b976d86. The materializer remains 95fa26897abf9f3533ce86c2ddd23dae92d151ce and its input 35e4de3bb24b261ac0862bd9a01b7051f27f8343. No new parent layer or SOURCE gate is introduced.

For each of the two Batch phases, the complete old command A becomes:

`A[:4] + [wrapper, "--diagnostic-input", diagnostic_input, "--diagnostic-input-sha256", sha256, "--"] + A[4:]`

The full command grows from 17 to 23 words. The 13 original words after the interpreter flags are preserved exactly after the delimiter. Removing the six inserted words reconstructs the entire original command. The wrapper's full fixed source and input are 1360fe740a1722d0537dcbb29f1678f8a4c009c6 and 5c5f76dd19bfd1f9143e27baffbe908773fe49ac; they are not rewritten here. Its input's historical Q/W provenance remains historical and is not relabelled as the new runtime.

Each phase still has the same 600-second supervisor limit. Wrapper startup, source/input identity reads, runpy startup, sampling, stop and join overhead all occur inside it. No extra deadline allowance, signal handler, stdout/stderr interception or process-cleanup replacement is added. A wrapper setup failure is a real failed process; a missing diagnostic footer is never used to invent the underlying process result.

The other 14 phase commands remain exact. In particular the ten stdout-adapted commands retain their original argument arrays. The original 16 phases, 9 SOURCE stages, 64 units, 65 compiler/linker processes per cold build, all 14 limits, all parent reports and independent run/read gates remain.

## Runtime and finite tests

The new Q input is 1,175 files / 164 Python files / 161,672,994 bytes. Its runtime has one retired path, three entered paths and 1,172 descriptors unchanged including key insertion order.

The new workflow input is 1,203 files / 185 Python files / 163,081,791 bytes. It has five retired paths, seven entered paths and 1,196 descriptors unchanged including key insertion order. The current checkout contains 1,214 paths: all 1,203 runtime files, the workflow input, the canonical workflow, and nine historical extra checkout paths already present in the HEADER workflow. All nine extra paths are retained and separately pinned; they are not counted as runtime. The retained checkout stays at 68 files.

The successor stdout test file retains the original 11 method names. Ten method bodies are unchanged. The existing argv method keeps all original assertions and adds explicit checks of the two diagnostic wrappers and both complete inner-argv inverses. The full new Q is reversed to the exact HEADER parent before every older inverse/test chain. The HEADER ten-test source is unchanged. Both suites remain inside the original 270-second preflight shell and five-minute step, with genuine inherited stdout/stderr and exit-code propagation.

The Python suites and producer were not executed by this author. The separate Diagnostic15 actual finite test must pass and the production source reviews must complete before root activates this candidate. The optional new pure-JS parser was checked once with 25 explicitly synthetic metadata cases and 102 assertions; that is not a SOURCE or native test.

## Two optional sidecar roles

The new workflow input schema is `heptatorch.main64-own-main-thread-diagnostic-two-cold.workflow-input.v1`. It declares 538 roles. The first 536 role records are the complete original ordered records. The only additions are:

| Role | Path relative to original workflow scope |
|---|---|
| build-source-batch-main-thread-samples-jsonl | build/processes/source-batch/main-thread-samples.jsonl |
| build-source-batch-read-main-thread-samples-jsonl | build/processes/source-batch-read/main-thread-samples.jsonl |

The original 209 priority roles and 25 required whole-body roles are unchanged. The two optional roles have a separate priority list after those 209. The original emitter remains byte-for-byte fixed. All COMPLETE/PART/INDEX/MISSING lines share its single original 2 MiB admission budget; INDEX_ONLY is never a body, and neither optional file is guaranteed a whole console packet.

Each producer sidecar is bounded to 65,536 bytes including every LF. Its producer enforces an exclusive same-root regular file, mode 0600, nlink 1 and no symlink. The collector does not claim to have independently observed those physical attributes merely because they appear in the source contract. Whole console bodies frequently carry no independent physical fact.

The unchanged Q output-tree traversal includes the sidecars whenever that original gate runs. The original per-file 64 MiB and tree 1 GiB limits, complete overflow ledger and all 14 toolchain limits remain unchanged. The unchanged final artifact upload retains the complete actual scope, including sidecars on failure when the scope exists. This construction does not download any artifact.

## Whole readback and incomplete observations

The new readback uses a distinct input/finding schema and requires the whole 538-role workflow input. An old 536-role reader is not silently accepted or retargeted.

All original archive, SOURCE, cold report, process, integer, gzip and transport gates remain. The original536 completeness predicates are evaluated independently from the two optional diagnostics. The new parser checks exact canonical ASCII JSONL, record byte limits, fixed header identities, original 13-word argv digest, saved runner PID/context, increasing slots, scheduled/observed times, frame-field and text bounds, footer counts/offsets and the producer's explicit reasons.

Missing or indexed files, missing footer, partial final bytes, malformed records, unknown context, late or missed slots, truncated stacks and the bounded sampling horizon remain INCOMPLETE. Valid received sample records remain available as descriptive observations alongside the full original raw body. They are not a complete runtime trace, CPU attribution, speedup measurement or proof of which unreported SOURCE stage ran. Neither diagnostic completeness nor incompleteness qualifies or fails underlying SOURCE by itself. Transport identity corruption remains an integrity error and is not suppressed.

The existing getters remain: `getWhole`, `getJSON`, and `getCompleteColdReport`. `getWhole` includes both optional JSONL roles and preserves empty strings, UTF8 raw or binary carriers and their original identities. `getMainThreadDiagnostics` returns derived bounded observations only. Future root persistence must retain original bodies and the full common-report raw within the same once invocation, rather than rebuilding reports from parsed records.

The supplied collector input is deliberately UNBOUND with null target/capture/registration/spec and no actual entry. Root must create a new registered run/job/head/attempt, exact capture path, dedicated entry and durable once reservation after publication. No old target, entry, log or archive may be replayed. The canonical workflow is unchanged by this package; the YAML is saved only as a continuation candidate. A physical alias preserves the complete original HEADER YAML for the full inverse.

## Limits and status

All original execution budgets stay exact, including 600-second Batch run/read, retained 2040, selected 900, archive 600, cold builder 330, individual tool 120, run 11524, independent outer read 600, controller 12424, execution step 211 minutes and job 249 minutes. No runtime-fit, RSS, SOURCE, native, numerical or formal-acceptance result is claimed. Formal acceptance remains outside this diagnostic package.

## Complete terminal storage compatibility

The original fixed capture helper dd7ee stores complete terminal UTF8 as `whole-file` at up to 550,000 bytes and as `complete-UTF8-parts` above that boundary. The first unactivated collector candidate accepted only the parts form; its complete source and input are retained under `before-capture-storage-v1/`.

The corrected collector accepts both original carriers. It checks the exact registered prefix and `complete-terminal.txt` path, the complete whole-file pin and identity, or the complete manifest, logical path, ordered physical part paths and offsets, each positive part at most 400,000 bytes, the cumulative byte boundary, and the joined whole identity. All original packet parsing, raw-body getters, 536 baseline roles, 538-role binding, diagnostic observations, SOURCE/native gates and budgets are unchanged. The 550,000-byte value is the original capture storage-form boundary, not an increase to the original 2 MiB console packet admission. No new global terminal ceiling is introduced.

This correction was checked by whole-source forward/inverse relationships and static source contracts only. No capture helper, actual reader factory, read method or old entry was invoked.
