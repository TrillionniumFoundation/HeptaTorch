# Root integration review after executor reset

This packet preserves the complete new root review of the unrestricted
constructor proof, its exact controller and input identities, four complete
replayed proof/control outputs, stdout, stderr and terminal result. The
22 members contain 3,337,846 bytes before transport compression.

Root independently fetched and checked all 69 published files (68 distinct
Git blobs), restored all 123 original members (33,212,389 bytes), and read
every restored byte and mode again. The four full replayed outputs match the
original producer bytes. The fresh review completed with exit code 0 and
empty stderr. The producer packet is preserved at commit
`fada91902f22f16c55e7462e74957d8cb7905a6d` in
`tools/current_runtime/successor_admission/constructor_unrestricted_reads_ng3951_v1`.
Its complete original input archive is the explicit dependency of this review;
this small packet does not duplicate that already published archive.

The reset observation explicitly records missing local originals from previous
root runs. Hashes and tool observations of a lost run do not replace its missing
physical input ledgers. New restoration and replay identities are kept separate.
The previously published Git proof packets survived.

To restore every complete review member and mode:

```sh
python3 -I -S -B recover.py --output /tmp/heptatorch-root-review-restored
```

Use the referenced constructor packet's `verify.py --replay` to run its portable
proof again. The root controller retained here includes its original absolute
review paths for exact historical provenance.

This is an integration and custody record. Global ownership, final Source33
admission, original35 qualification, and default promotion remain open.

