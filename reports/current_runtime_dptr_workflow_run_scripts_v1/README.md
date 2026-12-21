# Current-runtime and dptr workflow run-script extraction

This SOURCE package repairs the two remaining oversized literal `run` scalars in Root's fixed 33-workflow current-entry census. It changes seven production paths: two workflows, three exact extracted shell scripts, and the current-runtime checker plus its existing control fixture writer.

## Exact production behavior

| Workflow | Before oversized scalar characters | After maximum literal run characters | Preserved structure |
| --- | ---: | ---: | --- |
| current-runtime.yml | 32,865 | 4,630 | 2 jobs, 42 steps, 25 run blocks |
| hia-main3908-dptr-inline-native.yml | 82,306 and 30,689 | 696 | 1 job, 18 steps, 12 run blocks |

The current-runtime scalar is 32,869 UTF-8 bytes; its four additional bytes are preserved. The dptr scripts are ASCII. Each new `.sh` file is exactly the original decoded YAML literal scalar, including its original final newline. No shebang, shell prelude, numerical assertion, exception rule, or resource predicate was added to or removed from these three bodies.

The replacement run body first verifies the full script's fixed SHA256 and then sources it using `.` in the same existing Bash process. This retains working directory, step environment, existing shell options, exits, heredocs, and failure behavior. The scripts contain no GitHub `${{ ... }}` expressions that would require runtime substitution. The current-runtime summary's existing `always()` condition and eight outcome environment expressions remain in the workflow unchanged.

The current-runtime full checkout remains unchanged. Dptr's current-head sparse checkout adds `.github/scripts/main3908-dptr-inline`; its push-path list adds the two new script paths. Every historical pinned checkout is unchanged. The dptr native `if: "true"` condition remains exactly as it was. No independent native permission or source qualification is transferred by this repair.

## Direct consumer closure

`tests/check_current_runtime_admission.py` previously obtained the summary Python AST directly from the inline workflow heredoc. It now uses the existing physical `Inputs.bind` reader for both the complete workflow and complete extracted script. It requires one exact named summary step, the expected literal-run indentation, the complete hash-check plus same-shell-source wrapper, and the original shell prefix and SUMMARY EOF. It then feeds the complete original Python text to the existing AST checks.

All remaining checker code after this replacement is unchanged. In particular, the original failure guards, append rules, exact result counts, plan identities, and final exit checks are retained.

The existing controls' fixture writer now creates a complete synthetic external script and a hash-matched workflow wrapper. Each original malformed Python body is matched to its own hash, so its refusal still reaches the original AST condition. All 14 original cases, invocations, expected refusals, and summary obligations remain unchanged. This package has not executed those CPython controls.

The finite source review inspected the complete 33 selected workflows and 18 identified current consumer/dependency files. Their exact fixed input list is in review-input.json. The 31 other workflows are unchanged. No inspected consumer input map pins any of the four changed old source identities. Dptr's 397 current, 135 historical, and five transport source bindings are unchanged. Historical original workflow identities remain historical; they were not replaced with the newly derived current workflow identity. This is a bounded closure over the listed source graph, not a claim that every historical repository workflow was rewritten.

## Derivation and validation

`complete-generation.json` contains all seven complete afterimages, all four complete beforeimages, and all seven exact source edits with full forward and reverse reconstruction. The final generator performs 112 SOURCE checks. The finite reviewer performs 283 SOURCE checks. The fresh replay made 70 complete source callbacks, read 3,821,736 bytes, and reproduced the entire 764,987-byte generation and 76,774-byte review results byte for byte. Its own complete return is 27,097 bytes.

Every new production and evidence blob was created once and read back in full with Git identity, byte length, and SHA256 verification. The full replay captures were retained before comparison, and their exact immutable bodies are referenced by complete-fresh-capture-manifest.json without redundant copies.

At fixed commit d9b366b2e3e14c6db4710030c27ae385fefd6ceb, all four current beforeimages matched exactly and the three new script paths returned explicit 404. complete-current-beforeimages.json retains all seven full API returns. The Root publisher must compare the actual publication parent again before writing refs.

## Reproduce SOURCE review

Read replay.js and replay-input.json completely with their Ready identities. Evaluate the replayer in the ordinary SOURCE JavaScript host and call:

```javascript
const replay = new Function(replayRaw +
  '; return replayCurrentDptrWorkflowRunRepair;')();
const raw = await replay(replayInput, readRaw, capture);
```

`readRaw(pin)` returns the entire immutable UTF-8 source for a complete pin object. `capture(label, raw)` must retain the complete raw string before the replayer compares results. The return is a JSON string, not a parsed object. Bootstrap dependencies are fixed in the replay input and included in the publication roster as exact existing blob aliases.

## Preserved author history

The first generator compared job source offsets as well as job names; offsets move when a preceding run block is extracted. Its full thrown Error and original source are preserved. The final generator changes only that check to compare job names; the complete one-edit forward/reverse correction is retained. No production had been frozen at that first failure.

The initial tool-input interpolation syntax error happened before execution, and one exploratory path returned an explicit 404 before the correct coordinator contract was identified. Both observations are recorded with their actual scope. A later replayer-writing call was cancelled before dispatch and made no mutation. No failed or unknown actual scope was retried, and none of these SOURCE histories is labeled as an observed CI failure.

## Limits

These checks establish a source transformation and bounded consumer closure. No CPython, shell, native image, Torch, job-log reader, archive decoder, Actions parser, workflow dispatch, GO/START, or ref write was executed by this package. Existing numerical, Owner, ABI, stack, native, and current-runtime qualification obligations remain for actual CI. The official limit reference used by Root is https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idstepsrun .

Root remains the only publisher and actual executor. All prior actual failures and UNKNOWN scopes retain their original status.
