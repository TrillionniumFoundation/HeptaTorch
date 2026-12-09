# Shared resource physical readback API

This source-only checkpoint provides `resource_record.py`, SHA256 `deb1579674d861719d7f0e6e2e6420817b612386b2d3f2306c5d1ca7483b2073`. It imports the complete frozen `read_main.py` at SHA256 `fbde33a9a8e034aa499ad7ab19ab13b3adfca3e8ce13b071905c99921246570b` and calls its existing outer terminal, actual process, complete census, frozen-input and outer-envelope predicates without modification.

The helper has not yet completed an actual positive resource readback. Its 16 production terminal/scope refusal controls passed in an isolated local source-only run; they are explicitly synthetic and do not create native numerical results or substitute for the complete positive readback. The original common 45 controls remain separately recorded under `evidence/reader-controls-v1/`.

## Operation-specific reader

Use the same directory, spec, seal, real external H terminal/stdout/stderr and expected SHA256/job-ID command-line fields as `read_main.py`. The operation-specific reader must itself be source-bound.

```python
record = resource_record.open_record(
    args, Path(__file__).resolve(), expected_own_sha256,
    {"path": "tools/current_runtime/OP/qualify_main.py", "sha256": MAIN_SHA},
    expected_library_sha256=RESOURCE_LIBRARY_SHA,
)
try:
    for ordinal, process in enumerate(record["processes"]):
        replay = resource_record.session(record, ordinal)
        # This has consumed the original count.initialize frames.
        # Verify the original process family/path/count and replay every
        # unchanged original native fixture/execute/assertion statement.
        resource_record.close_session(record, replay, details=scope_details)
    resource_record.finish_record(record, {
        "saved_reference_only": True,
        "all_original_numerical_predicates_replayed": True,
        "cases": COMPLETE_ORIGINAL_CASE_COUNT,
    })
except BaseException:
    resource_record.failure(record)
    raise
```

The main role must be one of the exact original spec's preloaded sources. The returned record includes `state`, `ctx`, `strict`, `helper`, `main`, `qualifier`, `project`, `profile`, `admission`, `lib`, `target`, `processes` and `owners`.

`session` creates the original complete frame/Owner replay engine and consumes the original initialization. `close_session` requires every case frame to have been consumed, checks the original Owner baseline, consumes the one terminal public audit and verifies normal EOF. A callback must not consume that terminal audit itself.

`finish_record` refuses missing processes, unconsumed Owner archives or a changed case count. It checks all eleven original reference predicates, the complete 12567 installed entities before/after, the actual reference process against the pre-spawn intent and complete source/file/directory/mode/SHA rereads. It does not run native or Torch processes.

Set `all_original_numerical_predicates_replayed` to false when the operation-specific reader checks physical transport/resource evidence without replaying every original numerical predicate. A true value is reserved for an adapter that retains the original numerical statements and explicitly consumes the saved reference fixture. Neither choice claims a fresh reference execution.
