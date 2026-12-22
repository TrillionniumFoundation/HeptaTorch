# Nesterov actual-return assertion repair

The completed combined run51048085788 at3b84f3c printed both native optimizer observations and the fixed Torch optimizer observation, then failed the original strict reference reader. The third fixed optimizer case, `sgd-nesterov-maximize`, executes two real optimizer steps but never calls the scenario `need` helper. Its assertion list is therefore empty. The unchanged observation orchestrator accepts `all([])`; the unchanged strict reference reader additionally requires a nonempty assertion list.

The candidate wraps each already executed `opt.step()` call in `need(opt.step() is None, ...)`. The same two calls, backward operations, settings, snapshots and state reads remain in their original order. No arithmetic or acceptance threshold changes. The full file and original legacy function before/after/inverse are preserved, and a saved-input deterministic JavaScript generation passed20 checks.

`run_source_controls.py` executes the full original and candidate Python modules with an explicitly nonnumeric call-recording fixture. It also extracts and evaluates the complete original strict reader expression from its actual AST. The planned13 cases cover the actual empty-list failure, two successful step-return assertions, identical complete backend calls and nonassertion observations, first/second non-None returns, first/second original exceptions, and six unchanged strict-reader rejections. These controls have been authored and source-reviewed only at this readiness point; actual CPython, Torch and native execution are not claimed.

The legacy canonical optimizer file must remain intact because the original public SOURCE proof reads it through two historical mapped aliases. Joint integration uses the independently pinned candidate as the live execution role and a strict complete inverse for the original parent comparison. The workflow peer owns that combined step47/52 cascade. This package writes no refs and does not modify the old execution result.

CLI for actual SOURCE CI:

```sh
python3.12 -I -S -B continuation/optimizer_nesterov_assertions_v1/source-fix-v1/run_source_controls.py --repository "$GITHUB_WORKSPACE" --input continuation/optimizer_nesterov_assertions_v1/source-fix-v1/source-control-input.json --output "$RUNNER_TEMP/nesterov-source-controls"
```

Require status `PASS_NESTEROV_ACTUAL_SOURCE_RETURN_ASSERTIONS`, case_count13 and all13 complete records. Preserve the complete report even on exception. This regression grants no native mathematical qualification.
