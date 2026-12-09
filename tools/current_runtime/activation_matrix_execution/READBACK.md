# Live activation physical readback

The fixed `run.py` supervisor binds the complete candidate and both native builds before spawning a qualifier, records its actual process and complete stdout/stderr, and seals every output file and directory after that process terminates. Its source SHA256 is `4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65`.

`read_main.py` independently checks that live seal and its original external execution receipt. It executes the frozen case qualifier against recorded requests, responses, and physical Owner archives. It also reads all eleven pinned reference predicates and all 12567 installed entities before and after the original reference process. It neither starts native subprocesses nor imports Torch. The reader is source-bound at SHA256 `fbde33a9a8e034aa499ad7ab19ab13b3adfca3e8ce13b071905c99921246570b`.

The complete reader rejects altered terminal status, wrong job identity, incomplete stdout/stderr, extra or missing output files and directories, changed mode/size/SHA, unbound source snapshots, changed process identity and mismatched case/Owner/frame counts. Its numerical replay uses the original pinned `execute` function and all original cases; the reader does not replace reference values or relax a comparison.

## Actual verification status

The 45 source/record refusal controls completed on ai395 in job `1a25aed9efc-e37d-23103`, with authoritative exit 0 and complete durable stdout/stderr. The exact report, process terminal receipt and log bytes are in `evidence/reader-controls-v1/`. They cover 25 outer-process corruptions, 16 complete-census corruptions and 4 mutations of the actual frozen qualifier structure. Those controls use deliberately synthetic negative records and do not create native numerical results.

A complete positive readback of the repaired SiLU 820-case matrix remains pending until its actual supervised worker finishes successfully. Neither this document nor the negative-control report awards numerical qualification. Historical failing or incomplete executions are not read as successful seals.

## Reader invocation

Pass the original supervised output directory and exact original spec, the expected seal and reader SHA256 values, and separately saved actual H terminal status/stdout/stderr with their complete SHA256 values and full job ID. These values are mandatory command-line inputs; current log EOF without a successful authoritative terminal status is insufficient.

```text
python -I -S -B read_main.py
  --directory ORIGINAL_SUPERVISED_ROOT --spec ORIGINAL_SPEC.json
  --expected-seal-sha256 ACTUAL_SEAL_SHA256
  --expected-reader-sha256 fbde33a9a8e034aa499ad7ab19ab13b3adfca3e8ce13b071905c99921246570b
  --outer-terminal-status SAVED_H_STATUS.json --expected-outer-job-id FULL_ACTUAL_JOB_ID
  --expected-outer-terminal-sha256 ACTUAL_H_STATUS_SHA256
  --outer-stdout SAVED_H_STDOUT --expected-outer-stdout-sha256 ACTUAL_STDOUT_SHA256
  --outer-stderr SAVED_H_STDERR --expected-outer-stderr-sha256 ACTUAL_STDERR_SHA256
  --output FRESH_READER_OUTPUT
```
