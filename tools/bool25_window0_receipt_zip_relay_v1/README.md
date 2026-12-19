# Fixed Bool25 window 0 receipt ZIP relay

This independent source profile receives exactly artifact 17303509514 from successful job 155725689749 of run 50469059923, attempt 1, head 36d210adf67441623f4514cfc8145156dd431588. The whole ZIP is 30,660,103 bytes with SHA-256 f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e. The existing dedicated job-log call returned Transport closed without a body; this profile does not retry that call or treat it as a payload receipt. It downloads only this fixed receipt artifact through the original authenticated artifact downloader.

## Complete original evidence

The original two-window writer materialized all 19 current receiving metadata files and all 187 selected original files before dividing its log export. Consequently this receipt ZIP must contain all 206 files plus export-inventory.json, result.json, and the always-produced workflow-context.json: exactly 209 ordinary members. The current export inventory contains the first 188 global rows. The other 18 complete original files are still required in the ZIP. All 187 original content identities are independently bound to the full fixed historical inventory, including the 8,020,928-byte supervisor-python.bin. The 19 new receiving metadata files are current observations; their physical identities are never substituted for historical rows.

The complete original manifest is 30,113,850 bytes / 9c71821df023a9f76daf4638f30a1a58978a39843c11537ef755dff9908a9e6c. Ordinary receipt members remain limited to 64 MiB. Only selected/application/report.json may exceed that value, and only with this manifest, its exact path, and its full 68,518,546-byte / b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb identity. All central-directory extents are checked before decompression, and every complete decoded member is checked again after CRC32/SHA verification. The total expanded receipt limit remains 384 MiB.

The original ZIP reader and downloader are unchanged complete sources. ZIP directory, local headers, all name/extra/comment bytes, optional descriptors, CRC32, exact member order and extents, final records and EOF are retained in a complete structure report. The original ZIP is never recompressed. The source admission verifies every local source before use and rereads the full source lock, workflow, and every source through completion.

## Two explicit transports

The original binary ZIP is split into 46 consecutive ranges of at most 675,000 bytes. Each canonical base64 payload is at most 900,000 characters. Partition 0 carries raw ranges 0–22, bytes [0, 15,525,000), requiring 20,700,000 base64 characters. Partition 1 carries ranges 23–45, bytes [15,525,000, 30,660,103), requiring 20,180,140 characters. Their combined 40,880,140 characters do not fit the previous single 32 MiB transport.

Each new partition independently counts every complete payload plus its complete index against 32 MiB. Partition 0 includes the full original inventory, result, workflow context, original global failure inventory and diagnostic, ZIP structure, and complete source/official custody reports. Partition 1 also counts the final collection index. All budget calculations finish before the first Git blob creation. No actual metadata size or aggregate budget is asserted before acquisition.

Every payload and both complete indexes are created only as immutable blobs in the fixed repository and immediately fetched and compared in full. The last whole ZIP/source reread occurs after both partition indexes and all payloads have been read back, and before the final collection index is created and read back. Logs contain only small complete index locators and the complete bounded collection envelope. The workflow always archives complete local evidence, including a refusal.

## Preserved failures and scope

The original failed global export had 41,244,248 encoded characters against its unchanged 33,554,432-character limit. Its full inventory and failure diagnostic remain exact inputs. Receiving two new independent transports never changes that failure to a pass. The successful selected job and its successful parent receipt run remain distinct from the earlier failure.

This profile does not execute code from the archive, run Python/native/Torch from it, inspect Owner memory, rerun any application or native build, alter repository refs, create commits, or dispatch workflows. It excludes the other Bool receipt artifact and every Saved6 artifact. It retains original successful receipt claims as data without recomputing numerical qualification. Actual ZIP/member receipt and independent hosted reconstruction remain required before any receiving PASS. Application and image qualification remain separate.

## Entry and source derivation

The receiving CLI is relay.py --source-lock-sha256 <exact-lock-SHA> --output <fresh-directory> --cache <fresh-directory>, using CPython 3.12 -I -S -B and the original stack limit of 8192 KiB. A token is available only to the receiving step and is never retained; signed download URLs are not printed or archived.

The new driver is derived from the complete fixed Saved6 window 2 relay using 11 explicit whole-source edits. The old driver and both complete inverses are retained in source evidence. The contract and five-step workflow have complete field/structural inverse ledgers. The two older profiles remain unchanged. Source checks are preparation evidence and do not constitute actual artifact receipt.
