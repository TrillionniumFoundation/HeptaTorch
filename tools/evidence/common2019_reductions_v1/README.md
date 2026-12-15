# Complete reduction evidence transport

pack.py wraps the unchanged original archive_evidence.py and complete archive_readback.py. It requires an explicit plan of source roots, nonoverlapping includes and expected original report statuses. It preserves all selected file names, modes, metadata and bytes, rejects missing includes, rereads every tar member, compresses the verified tar, then reads every decompressed tar byte through final XZ CRC and rechecks the entire original source census and every file.

A successful archive is transport-only. It never changes a numerical result, a failed historical control, a native process receipt or a suite qualification. Both successful and failed records can be explicitly required by the plan. The original uncompressed tar and its manifest remain on disk alongside the compressed deliverable.

Run with assertion-enabled isolated Python:

    python3.12 -I -S -B tools/evidence/common2019_reductions_v1/pack.py --plan /absolute/plan.json --output /new/absolute/output

The plan has exactly roots (label-to-directory map), includes (label/relative selections) and required_reports (path/status pairs). Output contains complete.tar.xz, files.json and archive-receipt.json. At least10GiB must be free on /data and1GiB on / before starting. Source AST validation has run; an actual reduction archive has not yet run at this source checkpoint.
