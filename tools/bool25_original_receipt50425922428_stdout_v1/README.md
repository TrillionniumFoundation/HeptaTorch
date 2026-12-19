# Exact original Bool25 diagnostic stdout reader

This reader is bound to the published four-step receipt workflow at commit `40667f56ca2256d2e3e948b3762fa4a9be974c05`, run `50425922428`, attempt `1`, and job `155587349216`. It receives the complete official run/jobs/artifact JSON and complete job log. It does not dispatch a workflow or execute archive contents.

The factory first verifies all eleven published producer files and the corrected workflow, then reads the producer's exact contract, source lock, original fixture and diagnostic interface. The actual entry point requires terminal metadata. It preserves a failed workflow, a failed archive receipt, or a missing diagnostic without filling in expected observations.

One complete diagnostic stdout envelope is accepted. Its original Python `sort_keys=True, indent=2` file is reconstructed from exact JSON string and numeric tokens, preserving values such as `1.0` and integers outside JavaScript's safe range. The complete reconstructed raw file and its SHA256 are authoritative. The parsed JavaScript view is convenient for fields whose types and bounds are checked; large process metadata numbers may round in that view.

The reader independently checks all fourteen tensor fields, the original five-conjunct failure order, the full constructor and partial lifecycle, both complete byte arrays and their hashes, and every one of the six physical coordinates. It does not assume that the first difference is logical bytes or that Torch canonicalized the input. The original `0d0001000002ff09` physical input and all expected fields stay unchanged.

## Interface

Evaluate `identity.js`, then `receive.js`. Call `createBool25OriginalReceiptStdoutHost(sourceInput, identityTools)`. Call the returned `receive` with `{run_raw, jobs_raw, artifacts_raw, job_log_raw}` only after all metadata is terminal. The source input contains complete original producer text. No actual input is bundled because the workflow was still queued during source preparation.

## Scope

The complete diagnostic is received through an official log and tied to its emitted whole-file identity. This host does not independently receive the original two ZIP payloads, the complete original application/reference reports, or the actual receipt artifact. Their exact producer-reported identities are retained. A later existing-image application must bind and read those complete output files separately. This source result does not qualify a native image or change the original application failure.

The source review actually ran 42 checks, two literal-only JSON formatting examples, three malformed-JSON refusals and three whole-source refusals. These formatting examples are not fabricated actual diagnostics. An initial reviewer-only literal mistakenly used `diagnostic_pin` at the controller assignment; the original receiver assigns its returned `diagnostic`. The reviewer was corrected from the complete original source. The producer and workflow were not changed.

No actual diagnostic reception, Python, Torch, HIA VM or native execution was performed in this preparation.
