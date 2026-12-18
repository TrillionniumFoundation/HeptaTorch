# Complete observed mode rejection

All 12,567 immutable wheel members, totaling 751,277,549 bytes, were read in full. Their complete bytes and hashes matched. Every member failed the unchanged original installed-mode contract. The observed process umask was `0077`.

The complete per-member ledger is preserved in the five ordered base64 parts. Decode each part, concatenate in index order, verify the full gzip SHA-256, and decompress with CRC/EOF verification. The resulting original JSON is 10,963,447 bytes with the fixed SHA-256 in `index.json`.

The actual pip source explains every observed mode: 12,340 archive-0644 files and 65 archive-0664 files became 0600; 162 archive-0755 files became 0711 because pip explicitly adds executable bits. The original contract requires 0644 and 0755 respectively. `mode-analysis.json` checks that formula against all 12,567 recorded rows and records the whole actual pip source identities. It does not repair or qualify the failed installation.

The fresh installation uses a new root and the explicit 0022 launcher. Its eventual acceptance still requires the original seven processes, both complete independent installations, original private custody, whole member modes, physical identities, original snapshots and all unchanged budgets.
