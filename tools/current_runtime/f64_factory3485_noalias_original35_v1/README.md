# Alias-free source admission for the original acceptance suite

This separately named reader binds the complete 11,598,882-byte E48 source
from commit `92fb04548cb8d95c6eb9ec708099fff09b948503`. It preserves the
original full canonical800 parser, function inventory, roundtrip and all
68 numerical-body predicates. The source is SHA256
`e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d`.

The source callback has one explicit identity edit relative to the complete
BF callback. The eleven recorded inverse edits recover every original
callback byte. The checker retains all original predicates; its fixed
callback digest, edit count, source identity and byte count are derived in
`derivation.json`. The original controls change only their package path.

Actual isolated source processes passed the complete source check, the
original one-positive/ten-refusal controls and deterministic reconstruction
of all 30 dense units. The original process runner still applies a
1,200-second limit, 15-second cleanup, 4 GiB address-space limit and one CPU
to each child. No original numerical test population or threshold changes.

The 800-function inverse establishes full textual provenance. It does not
transfer numerical qualification from the old source. Fresh native cold
builds, the original reference environment and all original numerical gates
remain required for the E48 executable.

Complete original inputs, negative-control files and links, process requests,
terminal records, stdout, stderr and all generated units are preserved under
`reports/f64_factory3485_noalias_original35_v1/source-controls-and-partition-v1`.
