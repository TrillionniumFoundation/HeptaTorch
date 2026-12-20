# Complete root verification records, revision 3

This packet preserves complete fresh root verification for release/caller composition, history conditions revision 2, audit ordering, slot birth, and migration zero tails. It includes the first audit review failure, the newline-pin completion failure, and the corrected final comparison. The raw audit summary has five keys; the public summary adds four provenance fields. Complete objects and the checked projection are retained.

The source proof packets remain authoritative in commits a5d2f370f2bdde1ff12546a5e7f7dd503d44ad1c, 03c76e0324cc8552df1e86d0bc44701b832c4e57, ab51a65c345bb81b7784438f41bc3e7e764a0913, 9d8cc249ddaf90607f9c35d3a405019d6926f1e8, and afa8065c66ee1dec7cbfb0e2c265dcdf38dff363. Exact duplicate public inputs and previously archived originals are excluded by explicit path prefixes in originals-manifest.json. Newly produced full proofs, mutated complete HIA bodies, process requests, stdout/stderr, exit records, input ledgers, and comparison records are included.

Run python3 -I -S -B recover.py --output /absolute/fresh/path to recover every complete record. The reader checks every raw byte, mode, exact archive population and new physical identity, and confirms its public inputs remain unchanged. This is a custody replay of already executed root reviews; it does not rerun those proof programs. The embedded review records contain their full actual proof executions. No historical physical ledger is reused.

Overall qualification remains HOLD. The 17 full contracts remain open or in progress; source 33 is still 28 PASS / 5 FAIL. This evidence packet does not promote the NG3951 candidate or the default, and does not report native PyTorch parity or all blockers closed.

