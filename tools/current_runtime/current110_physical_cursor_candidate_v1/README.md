# HIA view-requires scan with a physical address cursor

This candidate changes the complete `to_view_sync_requires` HIA function. During
read-only scans within the same descriptor page and address-tag region, it
carries the translated physical address forward by the original 672-byte
stride. Tag transitions use the original translation; page boundaries and all
writes return to the original refresh path. Both complete eight-byte flag reads
retain their order. The entire mutation/refusal suffix is byte-identical to all
three recorded predecessors.

## Actual implementation and observations

Complete preparation checked all 110 files, 4,470 functions, 44,444 blocks,
210,388 instructions and the original 64-unit graph. The runtime body, provider
unit and manifest carry the single function change; 107 source files remain
unchanged. All 14 original limits remain in force.

The diagnostic build compiled one changed provider, reused 63 exact original
objects and linked the complete executable. Both actual processes exited zero
with complete stdout/stderr EOF and empty stderr. The build took 35.985474426
seconds. Its image is exactly 16,777,216 bytes, SHA256
`8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241`.
There is no spare space under the unchanged image cap. The separate original
65-process cold build remains required.

The actual model passed all 289 cases, 58 first-trap cases, 152 writing cases
and ten fault mutants. Its 205-function closure retains the other 204 bodies.
It preserves full original Owner results and ordered read subsequences for all
279 predecessor cases, including exact memory events for all 142 zero-only
cases. Retained evidence includes 431 complete Owner payloads and 720 event
streams: 2,160,666 events / 25,927,992 event bytes.

| Descriptor high water | Previous compact instructions | Physical cursor instructions |
| --- | ---: | ---: |
| 128 | 26,487 | 8,073 |
| 1,024 | 205,855 | 58,105 |
| 2,048 | 410,695 | 115,049 |

These are actual model instruction counts. Complete original 3,043-case worker
wall-time performance remains unqualified.

Native fixed-input execution passed all 12,220 frames and 140 full raw Owner
captures. The independent complete reader checked all five streams, all 140
new, previous and original expected Owners, all 150 original reference files
and 24 boundaries.

## Complete retained material

`DELIVERY_LEDGER.json` binds all 170 installed paths / 154 unique bodies.
`initial-attempt/` preserves 33 original controllers and reports, including two
actual model-controller failures and their full repairs. The initial temporary
capsules were lost during an executor reset; those missing original bytes are
not claimed recovered.

`recovered-v2/` retains the new actual source, native, model, fixed and paired
runs. All five outputs were completely captured to durable storage before the
next reset. Their 64 ordered transport parts preserve 766 logical files /
144,197,172 original logical bytes. Each complete compressed archive can be
recovered from its parts. Manifests retain all original capture descriptors;
no continuity of deleted temporary filesystem objects is claimed.

The new complete model proof differs from the old v3 proof only in its schema
version. Root decoded the entire new proof and reversed that one string to the
exact old full-proof SHA256. This verifies a whole-byte relation, not a replay
of the historical execution. Root also read all 154 complete Git bodies and
reconstructed all five compressed archives from every transport part.

## Open formal gates

Original full SOURCE, the independent 65-process cold build, both complete
original 3,043-case clients and original32 admission remain pending. The formal
pipeline is developed separately from this frozen candidate. Production counts
and all 2,590/688/17 target denominators are unchanged. All 17 full subsystem
gates remain open.
