# Six prior signbit attempts retained in full

This archive preserves versions 1, 2, and 4, both original-opcodes and u64max
profiles: six real failed attempts, each with zero HIA frames. It contains all
74 selected complete primary files, totaling 35,841,629 logical bytes. Whole
shared file contents are deduplicated into 45 objects without changing any
original byte. Binary supervisor executables are included, not omitted.

Each attempt includes its complete suite/native reports and native wrapper
request, process receipts, stdout and stderr. Where an actual reference process
was started, its complete report, intent, receipts, streams and supervising
Python/script copies are included too. The exact selected census is in the
index. Raw reference blobs, installed-wheel member captures, and later versions
are not claimed to be part of this archive. Version 3 performed source preflight
only and is not counted as an actual failed native attempt.

The independent root restore read every complete file, verified its SHA256 and
mode, joined both original process receipts and all stream bytes, and matched
all original failure outcomes. These checks preserve failures; they grant no
numerical qualification. The first exporter failed on a binary UTF-8 decode;
its original source is retained. The second exporter represented all files as
base64. The final exporter preserves the same byte identities while using
explicit UTF-8/base64 encoding and SHA256 object deduplication.

Run the separate restore reader with `--index INDEX --bundle BUNDLE --output
NEW_DIRECTORY` to restore literal originals. It invokes neither Torch nor HIA.
