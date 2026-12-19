# Complete Storage flag experiment originals

All 135 original source, observation, process, environment-manifest and custody-inventory files are preserved: 27,202,069 materialized bytes. The XZ archive is 2,372,528 bytes, SHA256 2e9134fca361a044a84c4a933981e5b92fcb13425493b334e3307e2ea25e5251. The unchanged public restorer actually verified every file and mode. The private installed runtime binaries are identified by the full inventories and are not duplicated in this archive.

Verify with `python3 -I -S -B restore.py --transport-root . --verify-only --report fresh-verification.json`, or replace `--verify-only` with `--output fresh-restoration`. Copies are new physical objects; historical identity metadata is retained without normalization.

The fixed reference completed32 cases/96 snapshots/all14 fields and restored both deterministic flags and warn-only state. No HIA native was executed. All four flag combinations yielded identical complete observations for each original input. The old Storage8 comparisons and their two failed raw-tail comparisons are unchanged. The separate source analysis traces the fixed upstream allocation path without manufacturing a replacement expected tail.
