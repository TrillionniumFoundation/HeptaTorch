# Existing expanded SOURCE workflow: Tensor truth successor

This package updates only `.github/workflows/hia-i64-expanded-source.yml`. It runs the separately sealed expanded Tensor truth SOURCE candidate. It creates no additional workflow or schedule and does not change the frozen four-family native matrix.

## Exact execution boundary

The original workflow blob is `273546f3c60031154ddf0cdb46f465fb6553e0d0`; the successor is `a00c163c4711bc6ada3c543106b8528e315c8f32`. The five sequential steps remain checkout, fresh scope preparation, SOURCE execution, stopped-output emission and complete artifact upload. Both scope preparation and artifact upload are byte-for-byte unchanged. The job remains `ubuntu-24.04-arm`, with a 20 minute limit. The SOURCE process retains `/usr/bin/python3.12 -I -S -B` and the original GNU timeout of 600 seconds with TERM followed by the original 30 second kill-after limit. Its complete stdout, stderr and exact exit status remain in the task scope.

The checked program is `continuation/i64_expanded_truth_client_v1/apply_client.py` at blob `e37c3f9ae6ec4ca63d40f4619e463ce7e8bf2346`; the input is blob `a02d572d375a0878cf0bdd0317f20780aa5d2e65`. Exact sparse checkout and push trigger lists contain 105 individual paths: the complete 102-file runtime, its input, the new emitter and this workflow. There are 70 Python files and 4,507,634 declared complete bytes. No runtime input is inferred from a directory wildcard.

## Complete output retention

The emitter adds the four full stage reports and all fourteen emitted client modules to the four original report/stream roles. Its 22 roles cover all 19 successful SOURCE files plus stdout, stderr and exit. Its original four functions, physical-file hashing, complete-read checks, framing prefix and one shared 2 MiB console budget are unchanged. Each present file is either emitted in full or represented by its complete identity as INDEX; no file is truncated. Missing outputs remain explicit MISSING records. The always-run artifact step retains the entire task scope, including complete files and failure evidence. An INDEX does not mean its full original body has been read by a later reviewer.

## Reproduction and evidence

`build_workflow.js` regenerates the entire successor from the exact original workflow and caller-bound full source input, with five reversible literal groups. `complete-derivation.json` also records the emitter's single reversible role-list replacement. `workflow-input.json` contains all 105 exact pins and all 22 output roles.

Load `replay.js` as a function and call it with the existing complete-identity helpers `H` and `IO`. It loads the sealed reviewer, repeats 80 construction predicates over nine whole input versions totaling 195,624 bytes, and requires the entire regenerated 5,163-byte finding to equal the sealed result. This hosted result is SOURCE construction evidence only. CPython, Bash, Torch, HIA and native execution remain pending. Historical truth SOURCE success is ancestry, not success of this successor.

The root writer must require the exact before-workflow identity and perform a fresh current-tree check before publication. This package deliberately does not claim current-tree presence or absence for the new paths. Publish its source candidate dependencies in the same commit if they are not already present.
