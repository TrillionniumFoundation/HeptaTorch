# Original 16 / 3043 local execution adapter

This adapter runs the unchanged independent-Python original16 or original3043 controller as one explicitly frozen local task. The supported task kinds are `native16` and `native3043`; each retains the original 1,200-second / 4-GiB task budget, 30-second request and 10-second replay limits inside the unchanged controller. The complete 31,062,600-byte Python 3.12 interpreter identity is fixed. Source, original64 cold and original318 continue to use their original adapters.

The supervisor, observation entry and receipt reader bind the complete launch, controller, interpreter, original stdin, effective cgroup hierarchy, commands, streams and terminal disposition. The default CLI prepares records only; `--execute` is the explicit dispatch switch. The public interface is:

```text
python3 -I -S -B RUN_LOCAL_TASK.py \
  --launch /absolute/frozen/LAUNCH.json --launch-sha256 WHOLE_LAUNCH_SHA256 \
  --controller /absolute/frozen/NEW_NATIVE_WORKER.py --controller-sha256 WHOLE_CONTROLLER_SHA256 \
  --task-kind native16 --unit heptatorch-r47-unique-native16.service \
  --output /absolute/fresh/output
```

Use `native3043` for the full original3043 controller. Supply a fresh unit and output directory. Dispatch must use a fully bound, newly qualified source/cold endpoint; preparation alone does not validate tensor behavior. No background schedule is installed.

## Actual validation

Root found that the initial derived supervisor still pinned two previous companion files. An actual frozen-launch preparation reproduced the failure. V3 changes exactly those two pin declarations; the complete forward and inverse texts are retained. The observation entry and record reader are byte-identical to V2. The actual preparation path then completed for both original16 clients and original3043 matching, with exits0/0/0. Twenty original actual/request/report/stdout/stderr records retain the original failure and the three successful preparations. Their wrapper rejects external child execution and network activity during these preparation invocations; none used `--execute`, started a service unit, compiled HIA or ran native.

The original reports' absolute paths are provenance. This package closes the supervisor's internal identity mismatch. The current `d41fb828…` native case397 release failure remains open; the next native request must bind the corrected source and its fresh original64 cold result. Historical qualification and full SOURCE admission are not transferred.
