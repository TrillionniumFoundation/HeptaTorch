# Exact v5 IO identity repair

The v5 launch request still contained the previous IO settings hash. The original outer runner correctly rejects that stale edge. This increment changes exactly two 64-hex metadata leaves: the IO settings hash in `RUN_SOURCE_INPUTS.json`, and that request's hash in `CONTROL_MANIFEST.json`. All executable SOURCE, runner, IO reader, model and supervisor bytes remain identical.

The complete repaired 23-file stage is embedded in `controls/stageV5bExecutionBundle.json`. `stage/` contains the two changed files; the other 21 files retain the full previous v5 bytes and identities. The original two file entities are retained after atomic exchange; their observed ctime changes are recorded explicitly.

## Actual verification

The repair job `1a2c27643b0-49c7-17a3a` and preflight job `1a2c2785589-49c7-17a7e` both exited 0, with complete durable output and both stream EOFs. The preflight retains all original controls: 5 positive / 24 negative, 5 targeted positive / 28 targeted negative, and 1 supervisor positive / 15 supervisor negative. It additionally executes the exact original outer-runner IO guard for 1 positive and 8 negative cases.

All 1,046 IO records and ten closed scopes are retained. The complete IO inventory differs only in the two repaired stage-file pins. Root independently checks the full six-edit preflight inverse, all 23 stage entities before and after, both preserved original file entities, complete process receipts, and the two exact inventory changes.

See [the actual full SOURCE run](../page_cursor_ai_source_v5_actual/README.md) for the subsequent original 180-second / 2-GiB admission.
