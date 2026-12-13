# Fixed masked_scatter reference and complete observation census

This increment records the actual fixed CPU reference and a separate read-only census of its complete observation stream. It supplies fixed expectations for a later native comparison.

## Actual execution

| Stage | Original job | Actual result |
| --- | --- | --- |
| Fixed reference | 1a26de4f299-10ced-11a16 | succeeded/0; 38,472 operator invocations, 30,464 successes and 8,008 RuntimeError refusals; no constructor refusal |
| Whole census | 1a26dfc3da7-10ced-11bd8 | succeeded/0; all 747,375,996 bytes through EOF, all 1,114,288 snapshots |

The reference pins PyTorch 2.15.0+cpu, wheel commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, wheel SHA256 0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3, and source revision 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Its complete generator/observer source was published in 2cc4c5c1f0835138eab953d1b51ebe6ab9413131.
All original eleven custody checks and 12,567 installed-file before/after checks passed. The census binds all 33 original source files and regenerates the exact ordered denominator. Whole observation SHA256: 8cedd2ba320d2a11ce609ee0b27332557b56f248c9add2b0e61dc576a69fe27a.

## Observed output semantics

All 30,464 successful initial outputs have Version 0. Every one of the 3,136 raw Bool cases has canonical output bytes: zero becomes 0, nonzero becomes 1, for both selected source and unselected self. The 56 outer-gap cases at inner length 65 are included. Their complete byte descriptions are published; root independently reconstructed every one of their 130 output bytes from full input bytes, offsets and strides.

| Refusal category | Cases |
| --- | ---: |
| Broadcast | 4,980 |
| Short source | 2,664 |
| Source dtype | 240 |
| Mask dtype | 120 |
| Canonical stride overflow | 4 |

All 112 original message variants are retained without truncating or normalizing the messages. All 1,603 group rows are present. Their 264,342 proposed descriptor creations and 1,260,168 proposed snapshot comparisons describe a future native plan; they are not native execution results.

## Complete files and transport boundaries

The source directory contains the complete census script, configuration, exact intent and local control history. original-review-README.md preserves the earlier unexecuted review text. This current evidence includes the actual original H and SDK capsules, every small physical output, both full additional output bodies, and root reviews.
The 747 MB observation body and remaining large census output bodies are external, with their full physical identities recorded. They are not claimed to have been transported into this commit. The original census actually streamed the entire observation body on its host. All ten output files also have independent complete size/SHA256/mode/single-link metadata.
Original failed SSH/unbounded-read responses and local correction history remain in the capsules. The earlier Oracle root review recorded a then-pending census; the later root closures complete that phase while retaining the original record.

## Qualification boundary

This increment adds no native, compiler or HIA-interpreter execution. It does not change canonical default800 or promote the full acceptance denominators of 2,590 native declarations, 688 derivatives and 17 systems. A new own cold build and native comparison, including the complete refusal and lifetime controls, remain required.
