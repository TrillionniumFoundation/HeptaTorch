# Original same-F64 arithmetic5088 on exact 2350: OPEN

Every original case and comparator was executed on source `2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a` and ELF `f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e`. The original gate remains **OPEN**: 5,084 cases passed and four retained original controls failed. The independent evidence replay passed; it does not change the original numerical conclusion.

## Observed original execution

- 5,088 fresh actual fixed-wheel reference cases and 5,088 native child sessions completed.
- 155,336 physical frames, 600,788 original assertions, and 45,924 Owner observations were retained. The complete successful cases contain 769,640 bitwise-compared elements; this count does not infer completion of the failed children.
- Cases 819, 1641, 2463, 3285 each reached the original “successful same public F64 arithmetic then invalid suffix rolls back allocation” assertion. Their final frame contains arithmetic opcode 2 with actions 1, 2, 3, 4 respectively, followed by the unchanged original opcode 125 suffix. The original expected status is 4; actual status is 7 with zero response records. All 34 frames of each failed child are decoded in `failure-diagnosis.json`.
- Later controls that those children did not reach remain unobserved. No comparison or opcode substitution was made, and no historical PASS was transferred.

## Complete integrity qualification

The independent reader reapplied the entire original comparator and exact retained failure type/message, comparison count, and child completion. It read all 61,979 original files, including 20,356 complete Owner XZ archives with 14,302,732, 864 decompressed bytes. It checked complete stream/XZ EOF, full bytes and file modes, every captured Owner archive, and all 5088 case joins. It does not reconstruct uncaptured intermediate Owner endpoints or execute HIA/Torch.

The complete private installation custody matched before and after: 17,482 installed files and 12,567 official wheel members. Both full 2350 build rechecks agreed on 366 inputs, 9 reports, 266 products, 86 native processes and 4 coordinator processes in `provided_exact_2330` mode. The actual outer job `1a27ed4cc34-10ced-21225` ended intentionally with exit 2, complete durable stdout 60,287 bytes, empty stderr, both EOFs, and no cancellation or timeout.

## Full reports

`qualification-complete.json` is the complete 181,110-byte outer report. The gzip files contain the complete 4,226,376-byte native report and 255,012-byte source-stage census. `pure-complete.json.xz` contains the complete 32,457,398-byte independent pure report. They preserve every JSON field and are full-byte readback checked after decompression. Each original failed observation and both terminal streams are included verbatim. `qualification-index.json` identifies every original report and keeps the OPEN conclusion separate from integrity PASS.

Source adapters were published independently at commit `a54b8d5ed2ade7deeba2ef78b38dddf7882e7838`. The original fixed driver, all reference and comparison functions, and both original 125 request sites remain unchanged; only complete exact 2350 admission is redirected through the full 800→775→773 inverse.

The desktop raw evidence remains preserved at `/data/heptatorch-26f138-same5088-actual-v1`. This report publication is not a Library archive of every raw Owner file; that archival step remains pending. It does not qualify all 35 groups, promote the default runtime, or establish a full PyTorch rewrite.

The first full Git read of the 7,449,658-byte gzip representation returned `Transport closed`. The original gzip and its identity are retained locally and in the unchanged export index. The published 2,145,844-byte XZ representation was decoded to the same complete JSON and then fully read back from Git byte for byte; no report field or outcome was removed. `publication-encoding.json` records this transport-only change.
