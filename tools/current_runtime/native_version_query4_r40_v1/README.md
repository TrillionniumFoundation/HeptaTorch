# Native Tensor version query, fixed v5 source

This independent capsule binds the exact `98b7b513...` 3906-function, 36-unit parent and reconstructs the exact `7c8dd094...` version-query candidate. It is not an arbitrary-main patch. Five complete native bodies change, 3901 remain unchanged, two source units change, and the original fourteen compiler limits stay fixed. No complete function moves or extra function definitions are introduced. The source external-call count is 32767 before and 32768 after.

## Reproduce the source

```sh
python3 -I -S -B apply.py --basis /absolute/exact/parent --output /absolute/new/candidate
python3 -I -S -B apply.py --basis /absolute/new/candidate --output /absolute/new/parent --reverse
python3 -I -S -B restore_frontend.py --output /absolute/new/heptatorch
python3 -I -S -B restore_frontend.py --output /absolute/new/old-heptatorch --before
```

Output parents must exist and each output root must be absent. Native application verifies and reconstructs all forty source and builder files. The frontend restorer verifies all thirteen fixed modules and the exact two module literals; it generates source without importing or executing the client. Its default restores the paired v5 client, while `--before` restores the exact older client. INPUTS.json and FRONTEND_INPUTS.json bind their separate complete execution closures. Both directions preserve full bytes and nine physical file fields. The source-only qualification actually executes both native directions, both frontend restorations, and four native refusal controls.

## ABI and paired frontend

Tensor._version sends opcode 96, query 4, in the HTINSP01 inspection frame. A successful response carries the native shared version in its value and has no payload. Query 4 avoids the view refresh and history-rebase paths used by metadata inspection. The complex guard admits this exact inspection mode while retaining other restrictions. The two paired Python changes add `_version` and select the inspection frame for queries 2 or 4. Qualification of old or differently merged modules does not transfer.

## Actual bounded evidence

The separately captured v5 cold build executed 36 compilers and one linker with no reused objects. Its actual ELF external-call count is 32768. The new source-only capsule does not repeat that compilation or any native/Torch execution.

The unchanged independent boundary78 run completed with 74 captured cases and four raised cases. Its groups contain 38/42 captured owned cases, 12/12 aliases and 24/24 packet controls. All lifetime checks and complete saved-wire replay passed. Four high-rank complex literal-construction contracts remain failed; `all78_contracts_pass` remains false.

The unchanged ROOT24 diagnostic contains 13 captured and 11 raised cases, five fully equal observed cases and nineteen cases with differences. All 1758 compared fields remain available, 46 observed version values match the reference, and all lifetime checks and saved-wire replay passed. The complete 24 observations are byte-identical to the prior v4 observations. This is not full ROOT24 semantic parity. Neither diagnostic computes expected tensor values in Python or changes an original reference.

The original source, cold-build, boundary and ROOT24 SDK returns are preserved as complete structured tool objects. Earlier v1-v4 failures are historical results and are not relabeled as current successes. All seventeen global gates remain HOLD and production_oracle_qualified remains false. No result transfers to the later combined runtime or a different frontend.
