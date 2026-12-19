# Independent review of actual 3838 F32 Saved fill refusal

This packet preserves the actual case 72 frame 16 public status 7, its complete 20-frame request/response streams, the exact source used by that native, and independently reproducible source analyses. No native, compiler, fixed-Torch collector, or admission producer was run by these reviews.

The full status-sink analysis closes all calls in the lookup/admit/post-admit/finish functions. The three unchanged scalar conversion functions are retained separately; no HIA scalar execution is claimed. The original diagnostic's unresolved `round_f16` builtin failure is preserved. Its v2 scope is explicit. `actual-review-v2-inverse.json` binds the actual on-disk scripts, including their physical final newline; the earlier prepared inverse described the in-memory strings and is retained as history only.

The complete ownership-source review identifies four distinct retain/release families sharing descriptor field +600: binary Saved payloads, geometric child views, masks, and history accumulators. The existing full binary Saved audit writes scratch +616, so a new admission needs a read-only derivation with the same complete identity tests. The illustrative counts are source-derived creation-path arithmetic, not private runtime-state observations. The original native failure and reference remain unchanged.

Run `review-v2.py --source <exact actual3838 aggregate> --originals originals --output <fresh directory>` and `ownership_review-v2.py --source <same exact aggregate> --output <another fresh directory>` to reproduce the two reports. Complete raw HIA bodies, report pins, both successful executions, and diagnostic failures are included. No repaired native or full-project qualification is granted.
