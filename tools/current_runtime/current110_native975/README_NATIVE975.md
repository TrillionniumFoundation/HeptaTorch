# Same-job CI execution of the complete original logical_not 975 contract

This route runs the original 731 cases and independent 244-case extension against genuinely collected Torch references. The complete `native_compare.py` is unchanged: 17,640 bytes, SHA256 `df74340680692ba3257a5242404f0aa484f2a0d844472a62984eb12b6c6a6db6`. The current110 source gate, all 65 actual build processes, all 64 full machine objects and stack paths are recomputed by the approved 34,307-byte CI admission module. No historical H execution or previous GitHub job supplies qualification.

## Production installation and invocation

Install these six exact files from this package into `tools/current_runtime/current110_native975/` in the checkout:

- `CI_ADMISSION.py`
- `CI_NATIVE975_AUTHORITY.py`
- `CI_REFERENCE975_PROVENANCE.py`
- `BIND_CI_NATIVE975.py`
- `RUN_CI_NATIVE975.py`
- `RUN_CI_NATIVE975_PIPELINE.py`

The workflow must complete the environment five-stage pipeline, the complete original975 reference pipeline, current110 toolchain reconstruction, current110 cold65, and current110 machine64 in **the same live job**. Existing archived reports are useful audit records but cannot satisfy the physical-version checks in a new runner. The current reference workflow is therefore a prerequisite to merge into that same live native job, not an artifact substitute.

After all those stages actually succeed, invoke the final pipeline with the observed report path and its whole-byte identity:

```bash
python3 -I -S -B tools/current_runtime/current110_native975/RUN_CI_NATIVE975_PIPELINE.py \
  --repo "$GITHUB_WORKSPACE" --head "$GITHUB_SHA" \
  --run-id "$GITHUB_RUN_ID" --attempt "$GITHUB_RUN_ATTEMPT" \
  --controls "$GITHUB_WORKSPACE/tools/current_runtime/current110_native975" \
  --reference-report "$ACTUAL_REFERENCE975_REPORT" \
  --reference-bytes "$ACTUAL_REFERENCE975_BYTES" \
  --reference-sha256 "$ACTUAL_REFERENCE975_SHA256" \
  --native-report "$RUNNER_TEMP/heptatorch-current110-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/native/result/REPORT.json" \
  --machine-report "$RUNNER_TEMP/heptatorch-current110-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/machine/result/REPORT.json" \
  --output "$RUNNER_TEMP/heptatorch-current110-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/native975-launch"
```

`ACTUAL_REFERENCE975_*` must be computed from the actual `RUN_ORIGINAL975_REFERENCE_PIPELINE.py` final report. The pipeline rejects absent reports, wrong head/run/attempt, a historical source schema, an existing output, or an incomplete source/reference authority. The actual aggregate uses the fresh environment's pinned Python with `-I -S -B`; it does not use the workflow's stock Python for reference semantics.

The pipeline starts `heptatorch-native975-<run>-<attempt>` with `MemoryMax=4294967296`, `RuntimeMaxSec=1200s`, `Nice=19`, `KillMode=control-group`, and no `CPUQuota` property. Its outer wait remains 1210 seconds. The full original 120-second per-frame timeout, 24 MiB allocation test, free-space and MemAvailable floors, and 200 MiB numerical output cap are unchanged.

## Exact source relationships

The complete historical generic verifier and H adapter remain unchanged. The new named CI branch derives the full original 7,273-byte generic build function with the existing two exact physical source/tool mappings plus one explicit schema/status mapping. It copies all 110 complete current files to a fresh isolated tree, so the original source-tree closed-set predicate executes unchanged. This projection has a new explicit CI schema; it does not relabel the current index as an old R53 index.

The whole actual CI controller's original startup-header functions are extracted from its fixed complete source and executed again against the complete current image, four fixed source/model inputs, exact stack proof, both guard pages, alignment and original 16 MiB/8 MiB limits. The result must equal the complete actual startup-header proof byte for byte.

Only two original comparison Python sources gain an explicit dispatch: `current_build.py.prepare` and `runtime_support.py.producer_inputs`. The original paths and all historical functions remain present. The factory separately records whole inverses for those two branches and for the actual `PRODUCER_BINDING.json` / `ORIGINAL_INPUTS.json` declarations. The remaining eight checkpoint files, including all numerical case, protocol, Owner and resource code, retain their whole bytes.

For both genuine references, the complete original reference binder is replayed against the live installation. The complete original reader executes twice as before. Its code object and every non-output global are retained; the sole `save` substitution compares each recomputed complete readback against its existing actual file. Wrong producer, collector argv, executable, source, install tree, or physical version remains a rejection. No actual reference report is rewritten.

## Outcomes and raw evidence

Let `BASE` be the current110 run root. The following are the fixed top-level paths; preserve them on failure as well as success:

| Role | Path under `BASE` |
| --- | --- |
| Pipeline start / final report | `native975-launch/START.json`, `native975-launch/REPORT.json` |
| Exact service argv and wait record | `native975-launch/launcher-native975/EXECUTION_ARGS.json`, `PROCESS.json`, `stdout`, `stderr` |
| Driver start / final report | `native975/START.json`, `native975/REPORT.json` |
| Actual service limits | `native975/OBSERVED_LIMITS.json` |
| Complete actual preparation | `native975/COMPLETE_PREPARATION.json` |
| Entire original generic preflight | `native975/COMPLETE_ORIGINAL_GENERIC_PREFLIGHT.json` |
| Exact aggregate request and command | `native975/ready/NATIVE_REQUEST.json`, `native975/EXECUTION_ARGS.json` |
| Child process and whole streams | `native975/CHILD.json`, `child.stdout`, `child.stderr`, `EMPTY_STDIN` |
| Complete final numerical file inventory | `native975/COMPLETE_NUMERICAL_OUTPUTS.json` |
| Full original aggregate outcome | `native975/actual-numerical/REPORT.json` or `FAILURE.json` |
| Original 731 report, cases and all sessions | Entire `native975/actual-numerical/original731/` tree |
| Additional 244 report, cases and all sessions | Entire `native975/actual-numerical/additional244/` tree |

The 110 copied source files are exactly listed in the preparation's output manifest. The same report lists every other ready product. The immutable installation tree itself is not a numerical artifact and should not be uploaded as one. Store complete native output files losslessly using an artifact archive and the complete inventory, rather than parsing and reserializing arbitrary u64 data or relying only on stdout.

Only the final status `PASS_COMPLETE975_GENUINE_CI_NATIVE_TORCH_COMPARISON` establishes this run's complete975 result. It still leaves full SOURCE, full3043 and whole-PyTorch qualification null. API112/copy112/fixed208 success is separate evidence and is not substituted for this contract.

## Local checks already executed

Run the included checker from the complete local package:

```bash
python3 -I -S -B CHECK_CI_NATIVE975.py --output LOCAL_NATIVE975_CHECKS.new.json
```

`LOCAL_NATIVE975_CHECKS.attempt1.json` records 91 actual local checks: all twelve original checkpoint files, both full source branches, five driver edits and four orchestration edits restored in both directions, all fifteen original process/readback helper bodies unchanged, lossless u64 JSON, physical-version/symlink/hardlink failures, a real unbound factory call that creates no output, and explicitly labelled reference/numerical report fixtures with concrete refusal mutations. These fixtures do not grant native or reference qualification. The independent interface review separately uses the actual CI3 70-input metadata and replays the complete generic derivation; it does not claim a live CI3 rerun.

All current production files are syntax-checked, but the new975 native route has not yet been executed. Git API publication was paused after the shared account's actual rate-limit response; the local delivery manifest retains full SHA256 and Git blob identities for later exact publication.
