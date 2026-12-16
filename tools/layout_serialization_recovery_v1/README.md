# Recover complete actual layout serialization observations

This read-only diagnostic recovers the original successful reference run 49916222896 at commit 270fdd8aeaa6f6bc172cfad775112a3d0ebf61ec. It adds no HIA implementation and grants no candidate qualification.

The reader verifies fresh official run and artifact metadata, all 924,140,712 ZIP bytes with the fixed original SHA-256, the three original ZIP members, both complete checksum lines, all 38,151 original TAR members in order, exact names/modes/ownership/nanosecond timestamps, every regular-file extent and digest, hardlink identities, symbolic targets, and the complete TAR through ZIP CRC and EOF. No archived code is executed and no archived links are followed. Only predeclared regular contents are written into a fresh diagnostic directory.

All 26 source snapshots must match independent full-file reads at the actual original run head. The entire original Python stream is retained, not a successful-outcome selection. All 7,043 primary rows are parsed without duplicate JSON keys or non-finite JSON literals; all 104 pickle rows, including 71 returns and 33 exceptions, are required. Every copy, deepcopy, reducer and pickle row is exposed with its original line number, complete original line text and SHA-256. The primary and serialization streams, original manifest/checksums, official metadata, original 26 source snapshots, reader and contract are archived.

The API credential is used only with api.github.com. The signed storage request has no API credential. The input artifact is not reconstructed from snippets or aggregate counts. Its fixed original digest is the authority; row counts are additional checks against the already retained complete official reference log.

The identity, path normalization, WholeStream, header validation and parse_tar helpers are copied byte-for-byte from the complete bitwise family transport published at c0b79e45bfc99fe8353f1c0aa0d2121578dfae92. Their full identities are recorded in source-contract.json. The diagnostic performs its own complete generic manifest validation and never calls the bitwise family selector or restore logic.

Before an actual successful run, this is source-only. The Python layout/memory-format implementation must independently execute ordinary CPython copy/pickle behavior and compare against these unchanged observations. This diagnostic does not authorize a lookup table of expected outcomes.
