# R54 SOURCE and small-integer reference checkpoint

This checkpoint preserves completed implementation changes and their actual
execution records. Full PyTorch replacement remains open.

## Exact SOURCE materialization

The ten empty lock files left by the existing binary writer are now included by
their exact paths, complete byte identities and observed filesystem versions.
No directory wildcard, ignored member or permission expansion was introduced.
The repaired installer completed successfully in job
`1a2c65f9eec-49c7-2057c`, materializing all 27 source controls. Its 732 complete
reads cover the same 362 fixed input identities before and after derivation.
The actual installer report, request, handoff, original process responses and
independent complete readback are retained under
`tools/current_runtime/r54_matching_source_stage_v2/actual_install_v3/`.

The subsequent full SOURCE run, job `1a2c66a1a77-49c7-207cd`, passed the complete
110-file mapping, all 64 units, the original 14 physical limits, SSA and CFG
checks. It then failed in the Query child. The actual child traceback identifies
`Path(mapping['candidate'])` being intercepted by the file-access adapter even
though that expression is used only for lexical path construction. The actual
child exited with code 1; it did not exceed its budget. The full original failure
and its exact child records are retained under `actual_source_v2/` and
`actual_query_failure_v2/`. A narrow lexical-path repair is in progress. Full
SOURCE admission and the matching endpoint's subsequent 65-step cold run remain
unqualified.

## Genuine reference results

The production reference binder completed in job `1a2c6682c19-49c7-2074e` after
fully reading and decoding the actual environment proof. All nine actual output
files have been read back in full. Their 159 inputs, 327 ordered input reads,
original environment process records and ten-field inverse were checked.
The preparation and actual output packages are retained under
`tools/current_runtime/r54_smallint_reference_bindings_v1/`.

Both reference populations have now executed successfully:

| Population | Calls | Actual job | Inner elapsed time |
| --- | ---: | --- | ---: |
| Original 731 cases | 2,193 | `1a2c6793539-49c7-20a3d` | 41.583869504975155 s |
| Additional 1,068 cases | 3,204 | `1a2c67a4936-49c7-20a80` | 49.1427345580305 s |

Both runs retained the original 600-second inner timeout, 610-second outer
timeout, 4 GiB memory limit, 12 MiB output cap and storage/memory floors.
Their supervisors reported complete unchanged sources, exit code 0, complete
stdout/stderr EOF and no violations. The exact launch, start, status and stream
responses are preserved in `reference_processes_v1/` beneath the reference
binding package. Complete result readback and HIA native comparison are next;
these reference passes alone do not establish native numerical qualification.

The default full-acceptance matrix is unchanged. No model, API, subsystem,
accelerator or complete PyTorch acceptance gate is inferred from these results.
