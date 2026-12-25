# NLL control-source workflow: job environment repair

The original fixed workflow contains `${{ runner.temp }}` in `jobs.source-control-extraction.env.NLL_CONTROL_ROOT`. GitHub's official Context availability table permits `github`, `needs`, `strategy`, `matrix`, `vars`, `secrets` and `inputs` at job-level env; it does not permit `runner` there. The same official reference defines `github.workspace`.

Official source: https://docs.github.com/en/actions/reference/workflows-and-actions/contexts

The candidate changes exactly one field, on line 24:

```yaml
      NLL_CONTROL_ROOT: ${{ github.workspace }}/nll-control-source-${{ github.run_id }}-${{ github.run_attempt }}
```

The previous value used runner.temp with the identical remaining suffix. The output is now a sibling of the existing control-package and source-donor checkouts under the workspace. The complete original admission code still requires a fresh direct physical output root outside both checkouts; those runtime checks are not weakened or replaced with a source-only assertion.

Complete before and after YAML texts are in complete-single-field-derivation.json. The full inverse restores all 43,319 original bytes; the candidate is 43,324 bytes. All other bytes are unchanged. Each of the three Python heredocs, including the terminal LF and its full indented representation, is byte-identical. Their fixed PROGRAM, INPUT and DONOR references, source roles, 2 MiB per-file packet limit, 8 MiB source-only console limit, 64 MiB raw return limit, 1,200-second extraction timer, supervision and all job/step timeout lines remain intact.

The original run 51853250360 at e03a4288b4fdd7276c83c86701d320fe6b1fab89 was reported by root as completed/failure with zero jobs. The check-suite annotation was not available. The source configuration defect is confirmed; this record does not claim that a retrieved annotation proved it caused that particular run failure.

Only immutable continuation candidates and metadata are created. No workflow is activated or rerun, no ref is written, and no logs or artifacts are fetched. The unrelated NLL 4403 cold-build candidate is unchanged. The author performed one direct small source comparison, 1,300 checks, now CLOSED; there is no author entry for root or peers to invoke. Independent review should inspect the single exact field and complete fixed code relationship directly.
