# Complete original Complex32-input population on native83e

Both clients executed all 257 Complex32-input cases selected from the entire
frozen 3043-case plan. The original observations, strict comparison, Owner
capture/release and whole native replay functions were executed unchanged.
Reference-case batch boundaries remain 128; all five selected batches completed
Owner/replay successfully for each client. Each process directly observed the
original 4-GiB aggregate cgroup limit and used a 1200-second outer timeout.

| Client | Observed | Exact matches | Differences | Wall seconds |
| --- | ---: | ---: | ---: | ---: |
| Canonical | 257 | 153 | 104 | 270.251 |
| Matching | 257 | 153 | 104 | 344.723 |

The 98 rank-5/6 failures occur during input construction, with the original
floating-point-only gradient TypeError. Six rank-1 boolean/integer conversions
reach the native runtime and return status 5. No difference was suppressed.
The native image is `83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab`.

`SUMMARY.json` records the complete failure classification and exact case2448.
Requests bind all original inputs and the current image/source. The H launch,
terminal and losslessly collected complete stdout records are retained here.
The complete per-case observations, differences, Owner records, wire captures
and replay records remain at the exact operator output paths in the requests;
they are not all embedded in this directory. The runnable controller is in
`tools/current_runtime/complex32_original_population_r47_v1`.

This execution establishes neither full SOURCE nor complete original3043
acceptance. Its terminal failures are preserved as the basis for further fixes.
