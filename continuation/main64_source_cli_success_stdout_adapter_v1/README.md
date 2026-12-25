# Five original SOURCE CLI success stdout adapter

This is an unactivated source component. It removes the repeated full report value from the successful stdout of the existing source, client, AdamW, fourteen-forward, and Conv CLI calls. Each original program still performs its complete bind, run/read, physical REPORT save, independent recomputation, encoded-byte comparison and strict decoded-value comparison.

The adapter calls each original API directly. It verifies the complete fixed original program, gives that module its original `__file__`, passes the original bind arguments and resolved predecessor paths, and uses the original bound encoder. It never invokes an original `main`, redirects either stream, catches an original exception, truncates output, or replaces a failure with a successful result.

## Exact successful output relation

For the original successful return object:

```python
summary = dict(result)
summary["report"] = result["report"]["fact"]
sys.stdout.buffer.write(original_encoder.encode(summary))
```

All fields outside `report` retain their original values. The complete fact is retained, including its physical identity fields. The original return object and its full `report.value` remain unmodified. The full REPORT file continues to exist and be independently read by the original code. Wrong status or report shape fails before the adapter emits a summary.

Original stdout or stderr written before return propagates unchanged. The existing utility still retains both real stdout files, compares `runner.stdout` with `supervisor-mirror.stdout`, verifies the full receipt, EOF and cleanup, and applies the existing exit and empty-stderr gates.

## Direct API mapping

| Stage | Binding slots | Encoder slot | Original action | Predecessors |
| --- | ---: | ---: | --- | --- |
| source | 4 | 1 | run_source / read_source | recovery |
| client | 7 | 2 | run_client / read_client | recovery, source |
| adamw | 6 | 2 | run_source / read_source | recovery, source, client |
| fourteen | 6 | 2 | run_source / read_source | recovery, source, client, adamw |
| conv | 6 | 2 | run_source / read_source | recovery, source, client, adamw, fourteen |

Every program and input is fixed by the exact locator in `interface-and-required-bindings.json`. The complete original program bodies were read; the five input descriptors are fixed by the original Q and are not claimed as newly read input bodies in this component.

## Q candidate and diagnostic phase

The candidate Q inserts this adapter before the original program argument for precisely ten commands, the run/read pair for each of the five stages. The original interpreter flags and every original option remain in the same order. Retained recovery, main recovery, Batch run/read and both cold commands are unchanged.

There are seven unique literal transformations with complete whole-file forward and inverse records. Only `bootstrap`, `commands` and `run` change among the 17 top-level functions. The other 14 complete function bodies, including `output_tree`, `calculate`, `verify_cold`, and `read_complete`, remain byte-identical.

After all sixteen phase receipts have passed, `run` sets its failure diagnostic label to `complete-result-validation` before `calculate`. This labels failures in final validation, report saving or the final independent read accurately. It adds no execution phase or role. The existing reader preserves worker failure values without a closed phase enumeration; an unknown label does not infer that a missing phase ran or grant qualification.

The original whole output tree gate remains 1 GiB, with the same inventory, per-file cap, exclusions and membership checks. The 14 original limits, 600-second SOURCE Batch cap, two 330-second cold caps, sixteen phases, 9 Batch stages, 536 roles, 209 priorities, 25 required whole bodies, and 2 MiB emission limit remain unchanged.

## Size evidence and its limits

The parent supplied actual4400 stdout sizes of 479486, 638767, 869342, 1118334 and 1447381 bytes for the five stages, with equal listed sizes for each run/read pair. Counting both real stdout copies gives 18213240 bytes.

The future saving is that total minus twice the sum of the ten new complete stdout sizes. Those new sizes have not been measured. This component does not claim that the change is sufficient to bring the complete output tree below 1 GiB, or that it changes execution time.

## Finite tests: provided, not executed

The standard-library test file contains 11 methods. They cover fixed source identity and regular-file checks, all five run/read parameter layouts, non-mutating summary projection, rejection of malformed returns, unchanged Q functions and all sixteen command layouts. Child-process tests check that noise, API errors, malformed results and encoder errors remain visible and nonzero.

Dispatch doubles and subprocess payloads use `TEST_ADAPTER_ONLY`; they are not original SOURCE success reports. The tests do not execute any original SOURCE API, HIA, native build or numerical case.

Run only after review, in a complete checkout with CPython 3.12:

```sh
python3.12 -I -S -B continuation/main64_source_cli_success_stdout_adapter_v1/tests/test_source_success_stdout.py --repository /absolute/repository
```

No Python compilation or test execution occurred while authoring this component. The direct source record contains 101 checks over 9 complete fixed source bodies (338172 bytes), alongside the new source transformations.

## Binding and review boundary

No runtime QI, Outer, PF, W, YAML or actual target is produced or changed here. The candidate Q uses a separate input namespace and explicitly admits the adapter into its exact runtime union. A future binding must derive the real new QI program/files/count/byte fields and all downstream authority changes; it must preserve every other existing gate and frozen historical input.

All new physical files are listed by READY. No callable author review entry is supplied or invoked, and no previously CLOSED entry is reopened. Independent peer review and actual finite test execution remain pending. The author also authored adjacent historical M/Q/Outer bindings, which is disclosed rather than treated as independent review.
