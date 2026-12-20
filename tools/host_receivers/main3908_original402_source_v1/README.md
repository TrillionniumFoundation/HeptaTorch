# Complete original402 host source receipt

This pure JavaScript reader consumes the complete result of the original 402-input CPython source job at commit `31e2b01c57b1965f75beb2e89fbe2c5c35129cee`. Its fixed run is `50580806652`, job `156073327693`, workflow `461018680`, attempt `1`.

The current official job remains queued. No original402 log or completed report has been received. The final host rejects the actual queued run before requiring any log. See `evidence/real-pending-control.json` and its complete official run input.

## Use

Instantiate `createOriginal402SourceReceiptReader(profile, dependencies)` from `host.js` with the exact `fixed-profile.json`. The four pure dependency functions are `identity`, `gitBlob`, `parseLossless`, and `restorePythonPretty`; their complete immutable identities are in `source-inputs.json`.

The identity source returns the original identity implementation. The Git helper takes the complete raw text and that implementation. The lossless source returns `parseLargeLosslessJson`. The formatter exposes `restorePythonPrettyFromCompleteCompactJSON(compact, strictParse)`; bind its second argument to the fixed lossless parser when supplying `restorePythonPretty` to the host.

Call `reader.admit(input)` with all seven complete raw strings: `complete_parent_contract`, `complete_checker`, `complete_coordinator_edits`, `complete_run`, `complete_jobs`, `complete_artifacts`, and `complete_log`. Before a first log read, check that the fixed official run and job completed successfully, then preserve the complete official responses and the complete unique job log. This reader performs no network or filesystem operations.

A successful admission returns the full semantic `receipt`, `complete_original_pretty_raw`, `complete_original_compact_raw`, and `producer_terminal`. Preserve each complete result. A later execution continuation uses the whole semantic receipt as `Q.semantic_ready`; a summary or wrapper around it is insufficient.

## Exact data and coverage

The formatter changes only whitespace outside JSON tokens. Original integer, decimal, string, and escape lexemes are preserved; it never reconstructs the original report through a JavaScript-number JSON round trip. Whole reconstructed pretty bytes must match the producer terminal. The existing public CLI report was restored exactly at 563,079 bytes, including four integer tokens beyond JavaScript's safe-integer range; the separate Generator result was restored exactly at 3,470 bytes.

The host joins the original 402 source declarations, all seven physical fields, compiled and loaded modules, 78 coordinator edits, 17 preserved definitions, all 35 argument groups, both Generator phases, all eight interpreter guard refusals, all eleven provenance checks, and the original Resource7 proof-JSON controls. The later F64 correction is a separate change.

The independent peer produced 597 finite source/formatter checks. Root reproduced its complete 109,855-byte fresh result, including 121 dependency and replay checks. This is finite source and representation verification. The peer did not independently fetch every one of the 402 source bodies and did not invoke a completed original402 admission.

## Execution boundary

The original402 source receipt records a completed CPython source check only when its real official inputs support that fact. It does not execute HIA, Torch, Python, an archive, or a native image on the host. It does not authorize the later activated 402 inputs, transfer old numerical results to a changed image, or establish full PyTorch compatibility. The active inputs require their own complete source result before native execution.

The complete before/after text, both edits, all inverse checks, original peer findings, and the corrected replay-wrapper history are retained with this publication. Existing source jobs and execution contracts are unchanged by this reader.
