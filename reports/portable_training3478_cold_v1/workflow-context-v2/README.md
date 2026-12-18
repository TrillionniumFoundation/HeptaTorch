# Workflow context recovery, execution marker v2

The first marker commit `8d900577de830192b0d1b5d523e37c80912c1bbf` created run `50255430754`. GitHub rejected the workflow before creating any job. Its complete API responses and the annotation observed on the actual GitHub run summary are retained. This attempt performed zero cold-build processes and supplies no physical or numerical qualification.

The annotation identifies three invalid references in the job environment: `runner.environment` at line 24 and `runner.temp` at lines 26 and 27. The official context table excludes `runner` from the job environment and admits it in a step environment. The prior YAML/Bash/marker controls did not check that GitHub-specific restriction; their limited source-control result remains unchanged.

The correction moves `runner.environment` into the disk-admission step environment. Immediately after setup-python, a new always-run initialization step obtains the two temporary output paths from the actual `RUNNER_TEMP`, `GITHUB_RUN_ID`, and `GITHUB_RUN_ATTEMPT` environment variables and appends them to `GITHUB_ENV`. It creates neither output directory. The complete and partial preservation steps require both paths to be nonempty, including when initialization fails, so an empty artifact path cannot become `/`.

The trigger and exact marker predicate require the new `execute-v2.json` and launch ID `portable3478-source-derived-double-cold-v2`. The old marker and failed run remain unchanged. This source correction does not trigger the double cold. Only a later commit adding exactly the new marker can do so. Manual reruns remain rejected.

All ten exact changes are recorded with positional forward/reverse recovery of the whole original 8,017-byte workflow. The original nine steps remain complete after the explicit marker, context, and missing-path guards. All 24 locked consumer files are reread unchanged. The input lock remains `9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76`. The source capsule, original 21/20 GiB gates, time limits, complete 96-artifact pair comparison, process streams, and physical binding checks are unchanged.

Actual local controls passed three positive and sixteen rejecting cases, six Bash syntax-only processes, and four embedded Python AST/compile checks. Eight explicit path/outcome combinations verify every preservation condition. The controls perform real local environment-file writes and use an explicitly injected Git-diff result for marker validation. They execute no Git, HIA, application native, or Torch process. These checks do not substitute for GitHub workflow validation or a successful cold build.

The complete control archive includes both intermediate source revisions, all inputs, outputs and receipts, empty directories, the symlink rejection input, and the newline-path rejection input. Its readback verifies every member type, mode, link target and complete file bytes, then consumes the entire compressed stream. The first intermediate correction's local PASS is retained with its exact scope; subsequent source review identified the missing-path failure case, which the final revision addresses explicitly.

Official context table: https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#context-availability
