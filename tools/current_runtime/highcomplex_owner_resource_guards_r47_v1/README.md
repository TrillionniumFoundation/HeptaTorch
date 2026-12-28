# High-rank complex Owner: three read-guard control-flow refinements

This is an isolated source component and a finite, fully recorded model result. It is **not** a passing result for the original high-rank complex196 Owner model, a physical full-feature SOURCE gate, or native compilation/performance.

## What changed

Three existing functions in `scan3920v1_00` have exact whole-function replacements:

| Function | Static blocks before → after | Assignment instructions before → after |
| --- | ---: | ---: |
| so_slot_lookup | 14 → 6 | 31 → 33 |
| so_storage_live | 7 → 5 | 22 → 21 |
| private_hold | 8 → 6 | 25 → 25 |

The original builder counts assignments using `raw.count(b" = ")`. The component therefore changes its instruction metric by **+1**, and static blocks by **−12**. Counting terminal lines as well would give −11 executable lines; that is a different metric and was the cause of the preserved V1 control failure.

There are no added functions, imports, exports, callee sites, or ABI changes. All original 38 feature bodies, both clients, and the three previously proved getter forwarders are unchanged. The existing original VM primitive whitelist remains `dptr/getw/so_uget`.

The changes collapse pure checks and control-flow joins. They preserve each effectful call and its arguments in order. In particular, slot lookup still performs the header read and the second header read inside `so_slot_at` before rejecting a zero generation. Refcounts, ownership flags, role, storage token, length, generation and liveness checks remain.

## Actual evidence

The unchanged 41-body case1002 construction was first instrumented. All 39 original checks, the complete 436,880-byte Owner buffer, calls, errors and original counters matched its previous record. Of 376,477 HIA block executions, the three selected guards accounted for 177,374. This is interpreter attribution, not native profiling.

V1 completed 288 symbolic assignments and six mutation rejections, then failed its newly added instruction-delta assertion after the original builder ran. It ended with exit 1 in 5.047 seconds, without a timeout. Its controls, original streams, report and partial proof remain in this package.

V2 changes only the two count declarations and the explicit new execution paths. Its HIA bodies, transform, independent relation verifier, full-HIA model and construction controller are the same bytes. It finished with exit 0 in 37.385 seconds under the original **60-second CPU/alarm and 2 GiB address-space limits**, with 2,336 stdout bytes and an empty stderr.

V2 covers:

- 288 independent symbolic assignments, preserving all ordered opaque call events and their prefixes, with six detected mutations.
- 255 full-HIA controls over the complete modeled Owner fixture, including real ordered byte reads, call arguments, rejected states, wrap boundaries and truncated physical buffers; five additional mutations are detected. These controls rename the complete five-function closure to prevent primitive shortcuts; they execute the pinned original 16,098-byte VM bodies.
- The original builder's complete 64-unit and 14-limit checks for the guard component on the frozen ef9b parent, unchanged ABI/import/export/DAG relationships, and exact aggregate application in both orders with the 41 existing feature/getter bodies.
- Two fresh executions of the same original case1002 construct, preserving all 39 assertions and all intermediate/final Owner memory, request, output, calls and reads.

For that pair, the block count changes from **376,477 to 281,359**. The entire reduction is checked against the exact guard entry counts: `8×10055 + 2×4714 + 2×2625 = 95118`. Read count remains **215,845** and every call count remains equal. CPU time was **10.480566906 → 9.234516776 seconds**, a ratio of 1.134933983. This single construction measurement does not establish that the full196 model will fit its unchanged 180-second limit.

## Files and replay boundaries

`source/` contains the final specification, exact transformer and two independent component verifiers. `controls/` preserves both count-control versions, the original same-construct controller, both launches and complete bidirectional code inverses. `attribution/` contains the previous one-construct hotspot instrument. Original actual records are under `records/hotspot`, `records/v1-failure`, and `records/v2-pass`.

The three original compressed proofs are transported by strict base64 chunks under `records/proofs`. Their complete compressed and decoded SHA256/length identities are in `INDEX.json`. This is lossless archival transport, not reconstructed execution evidence. The original proofs include full function endpoints, all symbolic/read controls, both fresh construction records, complete memory, and exact source/body relations.

Run `python3 -I -S -B READ_PACKAGE.py` for an offline record verification. It checks every manifest file, all full code inverses, each original compressed proof, the complete assertions/memory/counter relations and the preserved failed terminal. It does not execute HIA, rerun the construction, invoke SOURCE, compile a native image or update repository refs.

The historical execution inputs retain their original desktop paths and pins. This compact package does not embed another copy of the 110-file ef9b parent, original196 reference corpus or full41 model source. Those are explicit fixed inputs in the original requests and the already published parent/three-getter packages. The offline reader is self-contained for the records here; the historical construction CLI is not presented as a standalone source materializer.

## Qualifications that remain open

The earlier original196/180-second timeout remains incomplete. Numerical36 was already passed separately and was not rerun. No native image, stack, runtime, performance or full3043 qualification transfers to this component. The original limits and all original assertions remain in force for any later explicitly composed candidate.
