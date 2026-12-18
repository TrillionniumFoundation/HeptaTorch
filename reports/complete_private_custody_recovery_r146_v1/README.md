# Complete private custody recovery, R146

This publication closes the transport gap for the complete original private custody records. It does not execute Torch or native code, rescan the current private installation, or change any qualification counter or default runtime.

## Actual result

The isolated desktop data-only process `1a2876a07bd-774e-433f` exited 0. Authoritative terminal metadata confirms complete durable output, no truncation, 702 bytes stdout and 0 bytes stderr. The full request, controller, configuration, terminal metadata and streams are preserved here.

The reconstruction read all eleven previously published original214 archive parts, checked their full encoded and decoded bytes against the frozen Git hashes, reassembled the exact 4,148,980-byte XZ archive, and verified all 214 ordinary TAR members, all 29,049,046 logical bytes, original modes and the exact member census.

Both original custody members were restored byte-for-byte. Each is 12,636,109 bytes with SHA256 `0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92` and Git blob hash `7b3df892f9b40d1139715f4a6499617fca18dc89`. Their original JSON records describe 17,467 private files and 12,567 official members.

The restored before and after records are identical. Six complete actual custody files are also identical to them: before and after for the sigmoid r140 reference, tanh r142 reference, and double16 r146 reference. Every comparison covers 30,545 JSON objects, 17,966 arrays, 188,638 mapping entries, 107,796 array entries and 247,924 scalar values. The Python controller compares all parsed values with exact original JSON types, including arbitrary-precision integers.

All twenty source files were completely reread after reconstruction; their byte hashes and stable file identities were unchanged. The audit hook recorded zero child-process attempts and zero network attempts.

## Complete portable bytes

`portable-manifest.json` names all 43 complete base64 parts under `parts/`. Concatenating their decoded raw bytes yields the exact 1,909,932-byte gzip with SHA256 `1f415e7d51dc766f1a60bed4272a57efb33dd48a11f14cdb1ce8c60f23beb85c`. Decompression yields the complete original custody JSON, with no omitted entries. Both original member names are recorded because their bytes are equal.

Every part was independently read in full from desktop, posted as a Git blob and completely read back. The separately frozen `client-verifier.js` reassembled all 43 parts in the functions runtime, checked every SHA256, bounded gzip decoding and CRC32, then checked the full uncompressed SHA256 and parsed census. `client-verification.json` records this independent transport check. This is data processing only.

The pre-existing original archive and full 214-member manifest remain at `reports/clone_view100_fixed215_complete_physical_v1/package/`. The exact packet and member manifest are additionally referenced by their immutable Git blob hashes in this publication.

## Recovered desktop locations

The two complete restored files are at:

- `/data/heptatorch-custody-original214-reconstruction-r146-v1/reference100/complete-private-before.json`
- `/data/heptatorch-custody-original214-reconstruction-r146-v1/reference100/complete-private-after.json`

The full reconstruction report is at `/data/heptatorch-custody-original214-reconstruction-r146-v1/report.json`. Its exact bytes are preserved as `reconstruction-report.json`.

The unknown earlier transport job ending `42c5` was neither replayed nor cancelled. The Owner control session `93768` remains unconfirmed while the primary executor is offline. No conclusions about either job are inferred from this successful, separate data-only reconstruction.
