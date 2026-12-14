# Overlap view VJP1565: corrected SOURCE v3

The HIA candidate remains the complete 5,119,719-byte, 1,565-function source with SHA256 `a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661`. This revision corrects the SOURCE validation code after the original `19c10` failed by testing the tensor-root closure against the command-root count.

The new checker validates both complete dependency graphs: 92 tensor-path functions and 141 command-path functions, including all 49 command-only dependencies, every function body identity and all direct-call multiplicities. The full 1,312-function delegation set is checked separately. No HIA function body changed in this revision. The original 16-parameter parser limit, 18 source variants, 36 identity refusals, two positive controls, 18 typed bodies and one parser regression refusal remain required.

The complete package contains 261 source members and nine auxiliary members. All 231 copied members and 25 inline members retain their original immutable Git objects. Five package files and three auxiliary files change. Source permissions are explicit; the two historical 0600 files must not be silently materialized as 0644.

[ROOT review](root-review.json) and the [independent peer](independent-peer.json) each executed the complete pure-JavaScript reproducer. ROOT reproduced the entire saved 3,561-byte verification result and the exact 6,599,067-byte create-only input plan. [All original artifacts](complete-review-master.json) and the [reproduction guide](review/reproduction-guide.json) preserve full inputs and inverses. The new four physical execution inputs are being materialized under the exact plan; this publication does not claim a completed SOURCE, cold build, numerical reference or native run.

The old `19c10` FAILED1 and the original `1987d` historically UNKNOWN, future-fenced request remain recorded. Neither original request is replayed. Full PyTorch acceptance remains **0/2,590 native declarations, 0/688 derivative declarations and 0/17 systems**. Internal HIA function count is not the API completion count.
