# Exact Saved error bindings for the original backward(None) gate

## Change and evidence

The original ordinary-backward validator expected released-Saved code 5 for both floating dtypes. The complete captured failure e3fcc3367db610dd5dd280240a6b39b2b1720eda instead contains the original NativeError status 10 and its Saved-already-released message. This is a fixture error-channel mismatch for the fixed F32 ordinary backward route.

The unchanged complete HIA and client sources distinguish four cases:

| Fixed original case domain | Request | Complete response domain | Required error |
| --- | --- | --- | --- |
| float32 scalar-square, released graph | 57 | Atomic nonzero status, no rows | 10 |
| float32 scalar-square, Saved version mismatch | 57 | Atomic nonzero status, no rows | 6 |
| float64 scalar-square, released graph | 58 | Transport status 0; one opcode58 row; complete 32-byte four-u64 payload | 5 |
| float64 scalar-square, Saved version mismatch | 58 | Transport status 0; one opcode58 row; complete 32-byte four-u64 payload | 6 |

The F32 history preflight reads descriptor+328 and raises terror10 when the graph's Saved data has been released. The internal Saved version check's code5 is translated by graph_saved_check to public code6. The F64 ordinary-mul partial path raises semantic code5 and retains it in the first word and result value of the four-u64 partial response. These domains must remain distinct.

The new worker changes only PREFIX and the complete NativeAPI.validate_expected_error method. It binds dtype code, dtype name, word width, scalar-square graph, original expected error kind, exact opcode and exact response channel. The original one-backward-frame condition, RuntimeError condition, full partial payload comparison and original error-fact fields remain. It accepts no arbitrary error set. NativeError wording is retained as evidence, without claiming exact PyTorch text equivalence.

## Original execution population retained

Both actual images still execute two original before-client None refusals, followed by the complete original 28 cases and 46 backward attempts. Those attempts contain 34 successes, eight released-graph errors, four Saved-version errors and 22 None arguments. The fixed case source, Torch reference, client modules, original cleanup code, all eight Owner table zero checks, geometry hold checks, complete transport capture and stopped-process replay are unchanged.

The twelve existing expected errors all belong to scalar-square cases. Original mutation operations run under no_grad; they do not enable the client's float32 partial-backward flag. The float64 rank-zero nonleaf client selects partial58. No new protocol or memory tests are added.

## Complete production and input binding

The workflow preserves all 195 old runtime descriptors and adds only the new native worker/input and three caller entry programs. The exact closure is 200 files, 117 Python files and 10,945,499 bytes. The current checkout has 202 paths, including the workflow input and workflow; the retained checkout keeps its original 68 paths.

The caller, preflight and emitter each change only PREFIX. Every function in those three files is byte-identical to the original. The caller still reconstructs and verifies the original joint SOURCE, runs and independently reads the separately authenticated experimental empty-page producer, builds two fresh cold images, prepares the fixed private reference, collects the original Torch cases and checks both actual native images.

The old experimental HIA producer and cold qualifier are frozen. This repair does not change HIA, client code or existing compiler qualification. The experimental HIA aggregate remains d34e2b86e8bf1ffc942ca73155d19c6a5c59570f, 14,627,661 bytes, SHA256 d3832c6569c0a74bd4488a56d657cfb33604756c3d6ca38abb9b9396d2091d0d. Its previously documented object-statistics/reset/raw-node differences remain part of the experimental scope. No broad compatibility or selected-input qualification is granted.

The new workflow is .github/workflows/hia-empty-page-reclaim-backward-saved-status.yml. It retains the actual job empty-page-backward, current checkout .empty-page-backward-current, retained checkout .empty-page-backward-retained and the scope heptatorch-empty-page-backward-RUN_ID-RUN_ATTEMPT. All ten current public context fields remain real and are read through the unchanged caller.

## Budgets and retention

The original phase limits remain: SOURCE/client/reference/native phases 600 seconds where already specified; recovery, cold, reference preparation and reference parent phases 2040 seconds; original compiler/linker/child bounds unchanged. The workflow retains 360 minutes for the job, 350 minutes for the execution step, two minutes for preflight and five minutes for emission. These are preserved budgets, not a completion-time prediction.

All 187 output roles retain their exact relative order. The four original native-before/native-after failure roles retain priority. There is one shared 2 MiB console budget, complete-or-index output behavior and the unchanged complete artifact retention. Real CPython compiles every one of the 117 complete Python files before any project import.

## Reproducible hosted derivation

complete-derivation.json records five complete text routes, twelve exact literal groups, two JSON routes and 31 exact JSON field operations. Forward and inverse derivations retain complete source identities, original key ordering and original bytes.

complete-source-binding.json retains 24 complete HIA functions (111,285 bytes) projected from the fully reassembled original 6fa source. The entire 14,593,108-byte source is reassembled from 21 original parts. Replacing only the exact original ua2019_entry gives the experimental d34 aggregate and its exact inverse; the 24 error-path bodies and all other 4,210 functions remain unchanged. The original 2,227,036-byte wheel manifest is likewise reassembled from its six fixed physical parts.

The hosted review completed 2,802 predicates. Its 236 complete logical input records account for 42,812,131 bytes, including the two reassembled logical files; the underlying 234 physical blobs account for 25,991,987 bytes. The review does not execute Python, HIA or Torch.

Replay through review_entry.js using runSavedStatusBindingEntry(IO, H). It reads fixed complete source/derivation/reviewer inputs, reruns the review and requires the entire encoded result to equal hosted-review.json. Independent peers cover the exact worker binding and the complete caller/workflow interfaces.

The actual after-report and actual frames from the previous failed run were INDEX_ONLY. They are neither claimed as whole-read nor reconstructed here. The complete original failure is retained. No closed log or artifact was fetched again.

## Qualification

This package is ready for independent publication review and execution of the unchanged finite gate with corrected Saved bindings. New CPython, Torch, native, numerical and compatibility qualification remain pending. Only the root agent publishes refs and dispatches the workflow.
