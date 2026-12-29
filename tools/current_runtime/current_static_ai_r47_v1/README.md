# Complete current static construction: AI execution

The second AI execution completed the unchanged full current static construction and the original 64-unit physical gate under the original resource limits. This checkpoint retains the first failed execution, the exact preparation controls, and the complete second process report and streams. Ten of the eleven output artifacts have been read and independently decoded in full by the root reviewer. The remaining physical-gate artifact is being transported separately; this checkpoint does not mark that transport complete.

## Actual execution

- Job: `1a2c1309ed2-49c7-1430f`; exit 0, no timeout.
- Result: `PASS_COMPLETE_CURRENT_STATIC_CONSTRUCTION_AND_ORIGINAL_PHYSICAL64`.
- CPU: 16.436816168 seconds; elapsed: 16.757709252 seconds; maximum RSS: 887,256 KiB; cgroup peak: 1,012,285,440 bytes.
- Original limits: 60 CPU seconds, 90-second inner alarm, 95-second outer timeout, 2 GiB memory, nice 19.
- Exact current source: 4,461 functions, 44,272 blocks, 211,637 instructions, 26,487 external calls, 64 compilation units and all 14 original limits.
- Complete stdout: 104,760 bytes; stderr: 0 bytes. Raw MCP text is preserved so integer timestamps are not rounded during JSON decoding.

The first execution stopped at the parser memo's unsupported `co_branches` code field. Its original failure, reports and full read audit remain in `actual_v1/`. The second execution uses the separately checked memo v4 adapter, whose 65 reference calls, 195 actual calls and 28 controls are published in `../current_parser_memo_co_branches_r47_v1/`.

## Whole output custody

`actual_v2/` contains the original text artifacts and the complete original construction zlib encoded as a clearly named `.zlib.base64` file. Decode that file with ordinary base64 decoding to recover the exact original zlib. Its compressed identity is 1,207,850 bytes / `ab0a732ec6bce20b334c80537fb1587f4ff35c7901156f919780db8cfb6d976c`; full decompression yields 7,223,139 bytes / `59639eedd2e441852ae4a4d6d49db2b61a12857ef9c8f42e075e2275572a441c`.

`archive/` retains all 32 exact transfer payloads, requests, process records and independent readback records. `ROOT_TEN_ARTIFACT_READBACK.json` records the root's full envelope, original-byte and construction decoding checks. The saved outer `REQUEST.json` uses the controller's sorted serialization; its raw identity and the original request's raw identity are both preserved, and their complete parsed objects were compared. The initial eleven-file inventory remains unchanged as a historical record.

The separately pending physical artifact is 9,862,257 bytes / `ddc87c50cdd3a557185684c8e6376657907cec4ac42b467c92df097849d971f4`, with expected full decoded identity 56,277,536 bytes / `655d1250f202416bb208ad7786672c95a2035992f2afc0330c467134b3362a77`. A follow-up will add the complete payload and root decoding receipt after all 206 transport parts have been verified.

## Qualification scope

This is an actual static execution. It did not execute SOURCE, models, the compiler or native programs; full SOURCE admission remains null. It does not add native contracts or derivative contracts and does not qualify the newer R53 source or image. Production counters remain 0/2,590 native contracts, 0/688 derivative contracts and 0/17 complete subsystems.
